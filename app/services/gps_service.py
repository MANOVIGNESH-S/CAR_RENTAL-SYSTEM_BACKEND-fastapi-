from motor.motor_asyncio import AsyncIOMotorDatabase
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.vehicles import Vehicle
from app.models.bookings import Booking
from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Optional, Dict, Any
from bson import ObjectId
import requests
import math
import logging

logger = logging.getLogger(__name__)


class GPSService:
    def __init__(self, db: AsyncIOMotorDatabase, postgres_db: Session = None):
        self.db = db
        self.postgres_db = postgres_db
        self.vehicle_location = db.vehicle_location
        self.location_history = db.location_history
        self.SPEED_LIMIT_KMH = 80
        self.MOVING_SPEED_THRESHOLD = 5
        self._indexes_created = False
    
    async def _ensure_indexes(self):
        """Create unique indexes on collections to prevent duplicates"""
        if self._indexes_created:
            return
        
        try:
            # Get existing indexes to avoid conflicts
            existing_indexes = await self.vehicle_location.list_indexes().to_list(length=None)
            existing_index_names = {idx['name'] for idx in existing_indexes}
            
            # Only create if not exists
            if 'vehicleId_1' not in existing_index_names:
                await self.vehicle_location.create_index(
                    [("vehicleId", 1)], 
                    unique=True,
                    background=True
                )
            
            existing_history_indexes = await self.location_history.list_indexes().to_list(length=None)
            existing_history_names = {idx['name'] for idx in existing_history_indexes}
            
            if 'vehicleId_1_timestamp_1' not in existing_history_names:
                await self.location_history.create_index(
                    [("vehicleId", 1), ("timestamp", 1)], 
                    unique=True,
                    background=True
                )
            
            if 'bookingId_1_timestamp_-1' not in existing_history_names:
                await self.location_history.create_index(
                    [("bookingId", 1), ("timestamp", -1)],
                    background=True
                )
            
            if 'gpsDeviceId_1' not in existing_index_names:
                await self.vehicle_location.create_index(
                    [("gpsDeviceId", 1)],
                    background=True
                )
            
            if 'bookingId_1' not in existing_index_names:
                await self.vehicle_location.create_index(
                    [("bookingId", 1)],
                    sparse=True,
                    background=True
                )
            
            if 'timestamp_1' not in existing_history_names:
                await self.location_history.create_index(
                    [("timestamp", 1)],
                    expireAfterSeconds=7776000,
                    background=True
                )
            
            self._indexes_created = True
            logger.info("GPS Service indexes verified/created successfully")
            
        except Exception as e:
            logger.warning(f"Index warning (safe to ignore if already exist): {e}")
            self._indexes_created = True  # Continue anyway
    
    def _calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two GPS coordinates using Haversine formula"""
        R = 6371
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)
        
        a = (math.sin(delta_lat / 2) ** 2 +
             math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        distance = R * c
        return round(distance, 2)
    
    def _calculate_is_moving(self, speed: Optional[Decimal]) -> bool:
        """Calculate if vehicle is moving based on speed threshold"""
        if speed is None:
            return False
        return float(speed) > self.MOVING_SPEED_THRESHOLD
    
    def _is_speed_violation(self, speed: Optional[Decimal]) -> bool:
        """Check if current speed exceeds limit"""
        if speed is None:
            return False
        return float(speed) > self.SPEED_LIMIT_KMH
    
    async def _verify_vehicle_exists(self, vehicle_id: int) -> bool:
        """Verify vehicle exists in PostgreSQL"""
        if not self.postgres_db:
            return True
        
        vehicle = self.postgres_db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
        if not vehicle:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Vehicle with ID {vehicle_id} not found"
            )
        return True
    
    async def _get_active_booking(self, vehicle_id: int) -> Optional[str]:
        """Get active booking ID for vehicle"""
        if not self.postgres_db:
            return None
        
        try:
            from app.models.bookings import BookingStatusEnum
            
            # Query active bookings using correct attribute name and enum
            booking = self.postgres_db.query(Booking).filter(
                Booking.vehicleId == vehicle_id,
                Booking.status.in_([
                    BookingStatusEnum.confirmed, 
                    BookingStatusEnum.in_progress
                ])
            ).first()
            
            return booking.bookingId if booking else None
            
        except Exception as e:
            logger.error(f"Error getting active booking: {e}")
            return None
    
    async def update_vehicle_location(
        self,
        vehicle_id: int,
        gps_device_id: str,
        latitude: Decimal,
        longitude: Decimal,
        speed: Optional[Decimal] = None,
        heading: Optional[Decimal] = None,
        timestamp: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Update vehicle's current location with automatic field calculations"""
        await self._ensure_indexes()
        
        booking_id = await self._get_active_booking(vehicle_id)
        
        previous_location = await self.vehicle_location.find_one({"vehicleId": vehicle_id})
        
        current_timestamp = timestamp or datetime.utcnow()
        if previous_location and previous_location.get('timestamp'):
            time_diff = abs((current_timestamp - previous_location['timestamp']).total_seconds())
            if time_diff < 1:
                previous_location['id'] = str(previous_location.pop('_id'))
                return previous_location
        
        is_moving = self._calculate_is_moving(speed)
        
        total_distance = Decimal("0")
        if previous_location:
            distance = self._calculate_distance(
                float(previous_location['latitude']),
                float(previous_location['longitude']),
                float(latitude),
                float(longitude)
            )
            prev_distance = Decimal(str(previous_location.get('totalDistance', 0)))
            total_distance = prev_distance + Decimal(str(distance))
        
        max_speed = speed
        if previous_location and previous_location.get('maxSpeed'):
            prev_max = Decimal(str(previous_location['maxSpeed']))
            max_speed = max(speed or Decimal("0"), prev_max)
        
        trip_duration = 0
        if previous_location and previous_location.get('createdAt'):
            first_time = previous_location.get('createdAt')
            trip_duration = int((current_timestamp - first_time).total_seconds() / 60)
        
        speed_violation_count = previous_location.get('speedViolationCount', 0) if previous_location else 0
        if self._is_speed_violation(speed):
            speed_violation_count += 1
        
        location_data = {
            "vehicleId": vehicle_id,
            "gpsDeviceId": gps_device_id,
            "bookingId": booking_id,
            "latitude": float(latitude),
            "longitude": float(longitude),
            "speed": float(speed) if speed else None,
            "heading": float(heading) if heading else None,
            "isMoving": is_moving,
            "totalDistance": float(total_distance),
            "maxSpeed": float(max_speed) if max_speed else None,
            "tripDuration": trip_duration,
            "speedViolationCount": speed_violation_count,
            "timestamp": current_timestamp,
            "updatedAt": datetime.utcnow()
        }
        
        if not previous_location:
            location_data["createdAt"] = datetime.utcnow()
        else:
            location_data["createdAt"] = previous_location.get('createdAt', datetime.utcnow())
        
        await self.vehicle_location.update_one(
            {"vehicleId": vehicle_id},
            {"$set": location_data},
            upsert=True
        )
        
        if booking_id:
            await self._save_location_history(
                booking_id=booking_id,
                vehicle_id=vehicle_id,
                latitude=latitude,
                longitude=longitude,
                speed=speed,
                heading=heading,
                is_speed_violation=self._is_speed_violation(speed),
                timestamp=current_timestamp
            )
        
        updated_doc = await self.vehicle_location.find_one({"vehicleId": vehicle_id})
        if updated_doc:
            updated_doc['id'] = str(updated_doc.pop('_id'))
        
        return updated_doc
    
    async def get_vehicle_location(self, vehicle_id: int) -> Dict[str, Any]:
        """Get current location of vehicle"""
        location = await self.vehicle_location.find_one({"vehicleId": vehicle_id})
        
        if not location:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Location not found for vehicle {vehicle_id}"
            )
        
        location['id'] = str(location.pop('_id'))
        return location
    
    async def get_all_vehicle_locations(
        self,
        is_moving: Optional[bool] = None,
        has_booking: Optional[bool] = None
    ) -> List[Dict[str, Any]]:
        """Get all vehicle locations with filters"""
        query = {}
        
        if is_moving is not None:
            query['isMoving'] = is_moving
        
        if has_booking is not None:
            if has_booking:
                query['bookingId'] = {"$ne": None}
            else:
                query['bookingId'] = None
        
        cursor = self.vehicle_location.find(query)
        locations = []
        
        async for location in cursor:
            location['id'] = str(location.pop('_id'))
            locations.append(location)
        
        return locations
    
    async def _save_location_history(
        self,
        booking_id: str,
        vehicle_id: int,
        latitude: Decimal,
        longitude: Decimal,
        speed: Optional[Decimal],
        heading: Optional[Decimal],
        is_speed_violation: bool,
        timestamp: datetime
    ):
        """Save location to history - prevents duplicates"""
        await self._ensure_indexes()
        
        history_data = {
            "bookingId": booking_id,
            "vehicleId": vehicle_id,
            "latitude": float(latitude),
            "longitude": float(longitude),
            "speed": float(speed) if speed else None,
            "heading": float(heading) if heading else None,
            "isSpeedViolation": is_speed_violation,
            "timestamp": timestamp
        }
        
        try:
            await self.location_history.update_one(
                {
                    "vehicleId": vehicle_id,
                    "timestamp": timestamp
                },
                {"$set": history_data},
                upsert=True
            )
        except Exception as e:
            if "duplicate key error" not in str(e).lower():
                logger.error(f"Error saving location history: {e}")
    
    async def get_booking_location_history(
        self,
        booking_id: str,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        violations_only: bool = False
    ) -> List[Dict[str, Any]]:
        """Get location history for a booking"""
        query = {"bookingId": booking_id}
        
        if violations_only:
            query['isSpeedViolation'] = True
        
        if start_time or end_time:
            query['timestamp'] = {}
            if start_time:
                query['timestamp']['$gte'] = start_time
            if end_time:
                query['timestamp']['$lte'] = end_time
        
        cursor = self.location_history.find(query).sort("timestamp", -1)
        history = []
        
        async for record in cursor:
            record['id'] = str(record.pop('_id'))
            history.append(record)
        
        return history
    
    async def get_vehicle_location_history(
        self,
        vehicle_id: int,
        hours: int = 24
    ) -> List[Dict[str, Any]]:
        """Get location history for a vehicle"""
        start_time = datetime.utcnow() - timedelta(hours=hours)
        
        cursor = self.location_history.find({
            "vehicleId": vehicle_id,
            "timestamp": {"$gte": start_time}
        }).sort("timestamp", -1)
        
        history = []
        async for record in cursor:
            record['id'] = str(record.pop('_id'))
            history.append(record)
        
        return history
    
    async def fetch_gps_data_from_api(self) -> List[Dict[str, Any]]:
        """Fetch GPS data from external API (MockAPI)"""
        api_url = "https://68c557a5a712aaca2b687ffd.mockapi.io/api/gps"
        
        try:
            response = requests.get(api_url, timeout=10)
            response.raise_for_status()
            gps_data = response.json()
            return gps_data
            
        except Exception as e:
            logger.error(f"Error fetching GPS data: {e}")
            return []
    
    async def process_gps_data(self, gps_record: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Process a single GPS record from external API"""
        try:
            vehicle_id = int(gps_record.get('id', 0))
            gps_device_id = gps_record.get('gpsId', f'GPS-UNKNOWN-{vehicle_id}')
            latitude = Decimal(str(gps_record.get('latitude', 0)))
            longitude = Decimal(str(gps_record.get('longitude', 0)))
            speed = Decimal(str(gps_record.get('speed', 0))) if gps_record.get('speed') else None
            heading = Decimal(str(gps_record.get('heading', 0))) if gps_record.get('heading') else None
            
            timestamp_unix = gps_record.get('timestamp')
            if timestamp_unix:
                timestamp = datetime.fromtimestamp(timestamp_unix)
            else:
                timestamp = datetime.utcnow()
            
            existing = await self.vehicle_location.find_one({
                "vehicleId": vehicle_id,
                "timestamp": timestamp
            })
            
            if existing:
                return None
            
            return await self.update_vehicle_location(
                vehicle_id=vehicle_id,
                gps_device_id=gps_device_id,
                latitude=latitude,
                longitude=longitude,
                speed=speed,
                heading=heading,
                timestamp=timestamp
            )
            
        except Exception as e:
            logger.error(f"Error processing GPS record: {e}")
            return None
    
    async def sync_all_gps_data(self) -> Dict[str, Any]:
        """Fetch and process all GPS data from external API"""
        gps_records = await self.fetch_gps_data_from_api()
        
        processed_count = 0
        skipped_count = 0
        errors = []
        
        seen_records = set()
        
        for record in gps_records:
            try:
                vehicle_id = int(record.get('id', 0))
                timestamp_unix = record.get('timestamp')
                
                record_key = f"{vehicle_id}_{timestamp_unix}"
                
                if record_key in seen_records:
                    skipped_count += 1
                    continue
                
                seen_records.add(record_key)
                
                result = await self.process_gps_data(record)
                
                if result:
                    processed_count += 1
                else:
                    skipped_count += 1
                    
            except Exception as e:
                errors.append({
                    "record": record,
                    "error": str(e)
                })
        
        return {
            "total_records": len(gps_records),
            "processed": processed_count,
            "skipped": skipped_count,
            "errors": len(errors),
            "error_details": errors[:5] if errors else [],
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async def get_trip_summary(self, booking_id: str) -> Dict[str, Any]:
        """Get trip summary for a booking"""
        history = await self.get_booking_location_history(booking_id)
        
        if not history:
            return {
                "bookingId": booking_id,
                "totalDistance": 0,
                "maxSpeed": 0,
                "avgSpeed": 0,
                "speedViolations": 0,
                "duration": 0,
                "dataPoints": 0
            }
        
        total_distance = 0
        max_speed = 0
        speed_violations = 0
        speeds = []
        
        for i, record in enumerate(history):
            if i > 0:
                distance = self._calculate_distance(
                    history[i-1]['latitude'],
                    history[i-1]['longitude'],
                    record['latitude'],
                    record['longitude']
                )
                total_distance += distance
            
            if record.get('speed'):
                speeds.append(float(record['speed']))
                max_speed = max(max_speed, float(record['speed']))
            
            if record.get('isSpeedViolation'):
                speed_violations += 1
        
        avg_speed = sum(speeds) / len(speeds) if speeds else 0
        
        if len(history) >= 2:
            duration_minutes = int((history[0]['timestamp'] - history[-1]['timestamp']).total_seconds() / 60)
        else:
            duration_minutes = 0
        
        return {
            "bookingId": booking_id,
            "totalDistance": round(total_distance, 2),
            "maxSpeed": round(max_speed, 2),
            "avgSpeed": round(avg_speed, 2),
            "speedViolations": speed_violations,
            "duration": duration_minutes,
            "dataPoints": len(history)
        }

from fastapi import APIRouter, Depends, Query, HTTPException, status, BackgroundTasks
from motor.motor_asyncio import AsyncIOMotorDatabase
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from app.core.database import get_db, get_mongo_db
from app.core.security import require_admin, require_user, get_current_account
from app.models.users import User, Admin
from app.services.gps_service import GPSService

router = APIRouter()


# ========== VEHICLE LOCATION (REAL-TIME) ==========

@router.post("/vehicles/{vehicle_id}/location", status_code=status.HTTP_200_OK)
async def update_vehicle_location(
    vehicle_id: int,
    gpsDeviceId: str = Query(..., description="GPS device identifier"),
    latitude: Decimal = Query(..., ge=-90, le=90, description="Latitude (-90 to 90)"),
    longitude: Decimal = Query(..., ge=-180, le=180, description="Longitude (-180 to 180)"),
    speed: Optional[Decimal] = Query(None, ge=0, description="Speed in km/h"),
    heading: Optional[Decimal] = Query(None, ge=0, le=360, description="Heading in degrees"),
    timestamp: Optional[datetime] = Query(None, description="GPS timestamp (ISO 8601)"),
    mongo_db: AsyncIOMotorDatabase = Depends(get_mongo_db),
    postgres_db: Session = Depends(get_db)
):
    """
    Update vehicle location (called by GPS device webhook or background poller)
    
    **Automatic Calculations:**
    - `isMoving`: Based on speed threshold (>5 km/h)
    - `totalDistance`: Cumulative distance from start
    - `maxSpeed`: Highest speed recorded
    - `tripDuration`: Minutes since first location
    - `speedViolationCount`: Count of times speed exceeded 80 km/h
    
    **Duplicate Prevention:** Automatically skips if same timestamp exists
    """
    service = GPSService(mongo_db, postgres_db)
    
    return await service.update_vehicle_location(
        vehicle_id=vehicle_id,
        gps_device_id=gpsDeviceId,
        latitude=latitude,
        longitude=longitude,
        speed=speed,
        heading=heading,
        timestamp=timestamp
    )


@router.get("/vehicles/{vehicle_id}/location")
async def get_vehicle_location(
    vehicle_id: int,
    account = Depends(get_current_account),
    mongo_db: AsyncIOMotorDatabase = Depends(get_mongo_db),
    postgres_db: Session = Depends(get_db)
):
    """
    Get current location of a vehicle
    
    **Access Control:**
    - Users can see location of vehicles in their active bookings
    - Admins can see any vehicle location
    """
    service = GPSService(mongo_db, postgres_db)
    
    location = await service.get_vehicle_location(vehicle_id)
    
    # Access control: Users can only see their booked vehicles
    if isinstance(account, User):
        if location.get('bookingId'):
            from app.services.booking_service import BookingService
            booking_service = BookingService(postgres_db)
            
            try:
                booking = booking_service.get_booking_by_id(location['bookingId'])
                if booking.userId != account.id:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="You can only view location of your booked vehicles"
                    )
            except:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied"
                )
    
    return location


@router.get("/vehicles/locations")
async def get_all_vehicle_locations(
    is_moving: Optional[bool] = Query(None, description="Filter by moving status"),
    has_booking: Optional[bool] = Query(None, description="Filter by booking status"),
    admin = Depends(require_admin),
    mongo_db: AsyncIOMotorDatabase = Depends(get_mongo_db),
    postgres_db: Session = Depends(get_db)
):
    """
    Get all vehicle locations (Admin only)
    
    **Use Cases:**
    - Fleet management dashboard
    - Real-time vehicle tracking map
    - Monitoring vehicle movement
    
    **Filters:**
    - `is_moving`: true/false - Filter by movement status
    - `has_booking`: true/false - Filter by active booking status
    """
    service = GPSService(mongo_db, postgres_db)
    
    return await service.get_all_vehicle_locations(
        is_moving=is_moving,
        has_booking=has_booking
    )


# ========== LOCATION HISTORY ==========

@router.get("/bookings/{booking_id}/location-history")
async def get_booking_location_history(
    booking_id: str,
    start_time: Optional[datetime] = Query(None, description="Start time (ISO 8601)"),
    end_time: Optional[datetime] = Query(None, description="End time (ISO 8601)"),
    violations_only: bool = Query(False, description="Show only speed violations"),
    account = Depends(get_current_account),
    mongo_db: AsyncIOMotorDatabase = Depends(get_mongo_db),
    postgres_db: Session = Depends(get_db)
):
    """
    Get location history for a booking
    
    **Access Control:**
    - Users can see history of their own bookings
    - Admins can see any booking history
    
    **Filters:**
    - `start_time`: Filter from specific date/time
    - `end_time`: Filter to specific date/time
    - `violations_only`: Show only speed violation records
    """
    # Verify access
    if isinstance(account, User):
        from app.services.booking_service import BookingService
        booking_service = BookingService(postgres_db)
        
        booking = booking_service.get_booking_by_id(booking_id)
        if booking.userId != account.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only view your own booking history"
            )
    
    service = GPSService(mongo_db, postgres_db)
    
    return await service.get_booking_location_history(
        booking_id=booking_id,
        start_time=start_time,
        end_time=end_time,
        violations_only=violations_only
    )


@router.get("/vehicles/{vehicle_id}/location-history")
async def get_vehicle_location_history(
    vehicle_id: int,
    hours: int = Query(24, ge=1, le=720, description="Number of hours (max 30 days)"),
    admin = Depends(require_admin),
    mongo_db: AsyncIOMotorDatabase = Depends(get_mongo_db),
    postgres_db: Session = Depends(get_db)
):
    """
    Get location history for a vehicle (Admin only)
    
    **Use Cases:**
    - Vehicle usage analysis
    - Maintenance planning
    - Route optimization
    - Historical tracking
    
    **Parameters:**
    - `hours`: Number of hours to look back (default: 24, max: 720 = 30 days)
    """
    service = GPSService(mongo_db, postgres_db)
    
    return await service.get_vehicle_location_history(
        vehicle_id=vehicle_id,
        hours=hours
    )


# ========== GPS DATA SYNC ==========

@router.post("/sync/gps-data")
async def sync_gps_data(
    background_tasks: BackgroundTasks,
    admin = Depends(require_admin),
    mongo_db: AsyncIOMotorDatabase = Depends(get_mongo_db),
    postgres_db: Session = Depends(get_db)
):
    """
    Manually trigger GPS data sync from MockAPI
    
    **Source:** https://68c557a5a712aaca2b687ffd.mockapi.io/api/gps
    
    **Duplicate Prevention:**
    - Checks existing timestamps before processing
    - Skips duplicate records in the same batch
    - Uses unique indexes at database level
    
    **Note:** Background poller already runs this automatically every 10 seconds.
    This endpoint is for manual testing or forced sync.
    """
    service = GPSService(mongo_db, postgres_db)
    
    # Run sync in background
    background_tasks.add_task(service.sync_all_gps_data)
    
    return {
        "message": "GPS data sync started in background",
        "status": "processing",
        "note": "Duplicate records will be automatically skipped"
    }


@router.get("/sync/gps-data/status")
async def get_gps_sync_status(
    admin = Depends(require_admin),
    mongo_db: AsyncIOMotorDatabase = Depends(get_mongo_db),
    postgres_db: Session = Depends(get_db)
):
    """
    Get GPS sync status (synchronous version for testing)
    
    **Returns:**
    - Total records fetched from MockAPI
    - Records processed (new/updated)
    - Records skipped (duplicates)
    - Any errors encountered
    """
    service = GPSService(mongo_db, postgres_db)
    
    return await service.sync_all_gps_data()


# ========== POLLER CONTROL (ADMIN) ==========

@router.get("/poller/status")
async def get_poller_status(admin = Depends(require_admin)):
    """
    Get GPS poller status and statistics
    """
    from app.main import gps_poller
    
    if not gps_poller:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="GPS Poller not initialized"
        )
    
    return gps_poller.get_stats()


@router.post("/poller/interval/{seconds}")
async def set_poller_interval(
    seconds: int, 
    admin = Depends(require_admin)
):

    """
    Change GPS poller interval
    
    **Parameters:**
    - `seconds`: New interval in seconds (min: 1, max: 300)
    
    **Recommended Values:**
    - 2 seconds: High-frequency tracking (emergency, law enforcement)
    - 5 seconds: Real-time tracking (ride-sharing, delivery)
    - 10 seconds: Standard fleet tracking (rental vehicles) default
    - 30 seconds: Low-frequency tracking (long-distance, trucks)
    - 60+ seconds: Battery-saving mode
    """
    from app.main import gps_poller
    
    if not gps_poller:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="GPS Poller not initialized"
        )
    
    gps_poller.set_interval(seconds)
    
    return {
        "message": f"GPS poller interval updated to {seconds} seconds",
        "new_interval": seconds,
        "is_running": gps_poller.is_running
    }


# ========== ANALYTICS ==========

@router.get("/bookings/{booking_id}/trip-summary")
async def get_trip_summary(
    booking_id: str,
    account = Depends(get_current_account),
    mongo_db: AsyncIOMotorDatabase = Depends(get_mongo_db),
    postgres_db: Session = Depends(get_db)
):
    """
    Get trip summary for a booking
    
    **Returns:**
    - Total distance traveled (km)
    - Maximum speed recorded (km/h)
    - Average speed (km/h)
    - Speed violations count
    - Trip duration (minutes)
    - Number of GPS data points
    """
    # Verify access
    if isinstance(account, User):
        from app.services.booking_service import BookingService
        booking_service = BookingService(postgres_db)
        
        booking = booking_service.get_booking_by_id(booking_id)
        if booking.userId != account.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only view your own trip summary"
            )
    
    service = GPSService(mongo_db, postgres_db)
    
    return await service.get_trip_summary(booking_id)

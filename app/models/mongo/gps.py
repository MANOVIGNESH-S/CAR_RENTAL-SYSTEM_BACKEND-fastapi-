from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
from decimal import Decimal


class VehicleLocationDocument(BaseModel):
    vehicleId: int = Field(..., description="FK to vehicles.id in PostgreSQL")
    gpsDeviceId: str = Field(..., max_length=50)
    bookingId: Optional[str] = Field(None, description="Current active booking")
    latitude: Decimal = Field(..., ge=-90, le=90, decimal_places=6)
    longitude: Decimal = Field(..., ge=-180, le=180, decimal_places=6)
    speed: Optional[Decimal] = Field(None, ge=0, le=300, decimal_places=2, description="km/h")
    heading: Optional[Decimal] = Field(None, ge=0, le=360, decimal_places=2, description="Degrees from North")
    isMoving: bool = Field(default=False)
    totalDistance: Decimal = Field(default=Decimal("0"), ge=0, decimal_places=2, description="Trip total km")
    maxSpeed: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    tripDuration: int = Field(default=0, ge=0, description="Minutes")
    speedViolationCount: int = Field(default=0, ge=0)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    createdAt: datetime = Field(default_factory=datetime.utcnow)
    
    @field_validator('latitude', 'longitude')
    def validate_coordinates(cls, v, info):
        if v is None:
            raise ValueError(f'{info.field_name} cannot be null')
        return v
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            Decimal: lambda v: float(v)
        }
        json_schema_extra = {
            "example": {
                "vehicleId": 42,
                "gpsDeviceId": "GPS-DEV-001",
                "latitude": 13.082680,
                "longitude": 80.270721,
                "speed": 65.5,
                "isMoving": True
            }
        }


class LocationHistoryDocument(BaseModel):
    bookingId: str = Field(..., max_length=50, description="FK to bookings.bookingId")
    vehicleId: int = Field(..., description="FK to vehicles.id")
    latitude: Decimal = Field(..., ge=-90, le=90, decimal_places=6)
    longitude: Decimal = Field(..., ge=-180, le=180, decimal_places=6)
    speed: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    heading: Optional[Decimal] = Field(None, ge=0, le=360, decimal_places=2)
    isSpeedViolation: bool = Field(default=False)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            Decimal: lambda v: float(v)
        }


async def create_gps_indexes(db):

    await db.vehicle_location.create_index("vehicleId", unique=True, name="idx_vehicle_location_vehicle_unique")
    await db.vehicle_location.create_index("gpsDeviceId", name="idx_vehicle_location_gps_device")
    await db.vehicle_location.create_index("bookingId", sparse=True, name="idx_vehicle_location_booking")
    await db.vehicle_location.create_index("timestamp", name="idx_vehicle_location_timestamp")
    
    await db.location_history.create_index([("bookingId", 1), ("timestamp", -1)], name="idx_location_history_booking_timestamp")
    await db.location_history.create_index("vehicleId", name="idx_location_history_vehicle")
    await db.location_history.create_index("isSpeedViolation", sparse=True, name="idx_location_history_violation")
    
    await db.location_history.create_index(
        "timestamp", 
        expireAfterSeconds=7776000,  # 90 days
        name="idx_location_history_ttl"
    )
    
    print("GPS indexes created (including TTL for 90-day retention)")
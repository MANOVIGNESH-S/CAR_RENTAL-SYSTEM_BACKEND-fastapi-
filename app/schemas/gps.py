from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from decimal import Decimal


class VehicleLocationBase(BaseModel):
    latitude: Decimal = Field(max_digits=10, decimal_places=6)
    longitude: Decimal = Field(max_digits=10, decimal_places=6)
    speed: Optional[Decimal] = Field(None, max_digits=5, decimal_places=2)
    heading: Optional[Decimal] = Field(None, max_digits=6, decimal_places=2)


class VehicleLocationCreate(VehicleLocationBase):
    vehicleId: int
    gpsDeviceId: str = Field(max_length=50)
    bookingId: Optional[str] = Field(None, max_length=50)
    isMoving: bool = False
    totalDistance: Decimal = Field(default=0, max_digits=10, decimal_places=2)
    maxSpeed: Optional[Decimal] = Field(None, max_digits=5, decimal_places=2)
    tripDuration: int = 0
    speedViolationCount: int = 0


class VehicleLocationUpdate(VehicleLocationBase):
    isMoving: Optional[bool] = None
    totalDistance: Optional[Decimal] = None
    maxSpeed: Optional[Decimal] = None
    tripDuration: Optional[int] = None
    speedViolationCount: Optional[int] = None


class VehicleLocationResponse(VehicleLocationBase):
    id: int
    vehicleId: int
    gpsDeviceId: str
    bookingId: Optional[str]
    isMoving: bool
    totalDistance: Decimal
    maxSpeed: Optional[Decimal]
    tripDuration: int
    speedViolationCount: int
    timestamp: datetime
    createdAt: datetime

    class Config:
        from_attributes = True


class LocationHistoryBase(BaseModel):
    latitude: Decimal = Field(max_digits=10, decimal_places=6)
    longitude: Decimal = Field(max_digits=10, decimal_places=6)
    speed: Optional[Decimal] = Field(None, max_digits=5, decimal_places=2)
    heading: Optional[Decimal] = Field(None, max_digits=6, decimal_places=2)
    isSpeedViolation: bool = False


class LocationHistoryCreate(LocationHistoryBase):
    bookingId: str
    vehicleId: int


class LocationHistoryResponse(LocationHistoryBase):
    id: int
    bookingId: str
    vehicleId: int
    timestamp: datetime

    class Config:
        from_attributes = True
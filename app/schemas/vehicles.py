from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List, Dict
from datetime import date, datetime, time
from decimal import Decimal
from app.models.vehicles import VehicleCategoryEnum
from enum import Enum


class SortByEnum(str, Enum):
    relevance = "relevance"
    price_low_high = "price_low_high"
    price_high_low = "price_high_low"
    rating = "rating"
    newest = "newest"
    available = "available"


class VehicleBase(BaseModel):
    carId: str = Field(max_length=50)
    gpsDeviceId: Optional[str] = Field(None, max_length=50)
    name: str = Field(max_length=100)
    brand: str = Field(max_length=50)
    model: str = Field(max_length=50)
    modelYear: int
    category: VehicleCategoryEnum
    pricePerDay: Decimal = Field(max_digits=10, decimal_places=2)
    pricePerHour: Decimal = Field(max_digits=10, decimal_places=2)
    currency: str = Field(default="INR", max_length=10)
    shortDescription: Optional[str] = None
    fullDescription: Optional[str] = None
    whyChooseText: Optional[str] = None
    location: str = Field(max_length=100)


class VehicleCreate(VehicleBase):
    pass


class VehicleUpdate(BaseModel):
    gpsDeviceId: Optional[str] = Field(None, max_length=50)
    name: Optional[str] = Field(None, max_length=100)
    category: Optional[VehicleCategoryEnum] = None
    pricePerDay: Optional[Decimal] = None
    pricePerHour: Optional[Decimal] = None
    shortDescription: Optional[str] = None
    fullDescription: Optional[str] = None
    whyChooseText: Optional[str] = None
    availability: Optional[bool] = None
    maintenance: Optional[bool] = None
    location: Optional[str] = None


class VehicleResponse(VehicleBase):
    id: int
    rating: Decimal
    totalReviews: int
    availability: bool
    maintenance: bool
    mainImage: Optional[str] = None
    createdAt: datetime
    lastModified: Optional[datetime] = None

    class Config:
        from_attributes = True


class VehicleSpecificationBase(BaseModel):
    seater: int
    gearbox: str = Field(max_length=50)
    engine: str = Field(max_length=100)
    engineCapacity: str = Field(max_length=50)
    driveType: str = Field(max_length=50)
    fuelType: str = Field(max_length=30)
    exteriorColor: str = Field(max_length=50)
    interior: str = Field(max_length=100)
    mainImage: str
    interiorImage: Optional[str] = None
    sideImage: Optional[str] = None
    model3D_url: Optional[str] = None
    model3D_fileSize: Optional[int] = None
    model3D_format: Optional[str] = Field(default=None, max_length=10)

class VehicleSpecificationCreate(VehicleSpecificationBase):
    vehicleId: int


class VehicleSpecificationUpdate(BaseModel):
    seater: Optional[int] = None
    gearbox: Optional[str] = None
    engine: Optional[str] = None
    engineCapacity: Optional[str] = None
    driveType: Optional[str] = None
    fuelType: Optional[str] = None
    exteriorColor: Optional[str] = None
    interior: Optional[str] = None
    mainImage: Optional[str] = None
    interiorImage: Optional[str] = None
    sideImage: Optional[str] = None
    model3D_url: Optional[str] = None
    model3D_fileSize: Optional[int] = None


class VehicleSpecificationResponse(VehicleSpecificationBase):
    id: int
    vehicleId: int
    model3D_uploadedAt: Optional[datetime] = None
    lastModified: Optional[datetime] = None

    class Config:
        from_attributes = True


class VehicleFeaturesBase(BaseModel):
    keyFeatures: Optional[List[str]] = None
    luxuryFeatures: Optional[List[str]] = None
    safetyFeatures: Optional[List[str]] = None
    rating: Optional[Dict[str, float]] = None


class VehicleFeaturesCreate(VehicleFeaturesBase):
    vehicleId: int


class VehicleFeaturesUpdate(VehicleFeaturesBase):
    pass


class VehicleFeaturesResponse(VehicleFeaturesBase):
    id: int
    vehicleId: int
    lastModified: Optional[datetime] = None

    class Config:
        from_attributes = True


class VehicleTestimonialBase(BaseModel):
    testimonialText: str
    testimonialAuthor: str = Field(max_length=100)
    testimonialLocation: str = Field(max_length=100)
    rating: Decimal = Field(ge=1, le=5, max_digits=3, decimal_places=2)


class VehicleTestimonialCreate(VehicleTestimonialBase):
    vehicleId: int


class VehicleTestimonialResponse(VehicleTestimonialBase):
    id: int
    vehicleId: int
    createdAt: datetime

    class Config:
        from_attributes = True


# FILTERS
class VehicleFilters(BaseModel):
    search: Optional[str] = Field(None, description="Search by brand, model, or name")
    category: Optional[List[VehicleCategoryEnum]] = Field(None, description="Filter by categories")
    brand: Optional[List[str]] = Field(None, description="Filter by brands")
    seater: Optional[List[int]] = Field(None, description="Filter by seating capacity")
    fuel_type: Optional[List[str]] = Field(None, description="Filter by fuel types")
    gearbox: Optional[List[str]] = Field(None, description="Filter by transmission")
    min_price: Optional[Decimal] = Field(None, ge=0, description="Minimum price per day")
    max_price: Optional[Decimal] = Field(None, ge=0, description="Maximum price per day")
    min_rating: Optional[Decimal] = Field(None, ge=0, le=5, description="Minimum rating")
    available_only: Optional[bool] = Field(None, description="Show only available vehicles")
    location: Optional[str] = Field(None, description="Filter by location")
    start_date: Optional[date] = Field(None, description="Booking start date (YYYY-MM-DD)")
    end_date: Optional[date] = Field(None, description="Booking end date (YYYY-MM-DD)")
    start_time: Optional[time] = Field(None, description="Booking start time (HH:MM:SS)")
    end_time: Optional[time] = Field(None, description="Booking end time (HH:MM:SS)")

# PAGINATION RESPONSE
class PaginatedVehiclesResponse(BaseModel):
    total: int
    page: int
    page_size: int
    total_pages: int
    vehicles: List[VehicleResponse]


# COMPLETE VEHICLE WITH SPECIFICATIONS
class VehicleDetailResponse(VehicleResponse):
    specifications: Optional[VehicleSpecificationResponse] = None
    features: Optional[VehicleFeaturesResponse] = None
    testimonials: List[VehicleTestimonialResponse] = []

class VehicleTestimonialUpdate(BaseModel):
    testimonialText: Optional[str] = None
    testimonialAuthor: Optional[str] = Field(None, max_length=100)
    testimonialLocation: Optional[str] = Field(None, max_length=100)
    rating: Optional[Decimal] = Field(None, ge=1, le=5, max_digits=3, decimal_places=2)
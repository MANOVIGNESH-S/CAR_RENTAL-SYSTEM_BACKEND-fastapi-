from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from enum import Enum


class ReviewStatusEnum(str, Enum):
    approved = "approved"
    pending = "pending"
    hidden = "hidden"


class AdminResponseNested(BaseModel):
    message: str = Field(..., max_length=500)
    respondedBy: int = Field(..., description="Admin ID")
    respondedAt: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}


class ReviewDocument(BaseModel):
    userId: int = Field(..., description="FK to users.id")
    bookingId: str = Field(..., max_length=50, description="FK to bookings.bookingId")
    vehicleId: int = Field(..., description="FK to vehicles.id")
    rating: Decimal = Field(..., ge=1, le=5, decimal_places=2)
    reviewText: str = Field(..., min_length=10, max_length=2000)
    helpfulCount: int = Field(default=0, ge=0)
    images: Optional[List[str]] = Field(default_factory=list, max_items=5, description="S3/CloudFront URLs")
    adminResponse: Optional[AdminResponseNested] = None
    reviewDate: datetime = Field(default_factory=datetime.utcnow)
    status: ReviewStatusEnum = Field(default=ReviewStatusEnum.pending)
    
    @field_validator('rating')
    def validate_rating(cls, v):
        if v < 1 or v > 5:
            raise ValueError('Rating must be between 1 and 5')
        return v
    
    @field_validator('images')
    def validate_images(cls, v):
        if v:
            for url in v:
                if not url.startswith(('https://cdn.', 'https://s3.')):
                    raise ValueError(f'Invalid image URL: {url}')
        return v
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            Decimal: lambda v: float(v)
        }
        json_schema_extra = {
            "example": {
                "userId": 123,
                "bookingId": "BK123",
                "vehicleId": 42,
                "rating": 4.5,
                "reviewText": "Great experience! Clean car and smooth process.",
                "images": ["https://cdn.example.com/review1.jpg"]
            }
        }


async def create_review_indexes(db):
    """
    Critical indexes:
    - Unique (userId, bookingId): One review per booking per user
    - (vehicleId, status): Show approved reviews for vehicle
    """
    await db.reviews.create_index([("userId", 1), ("bookingId", 1)], unique=True, name="idx_reviews_user_booking_unique")
    await db.reviews.create_index([("vehicleId", 1), ("status", 1)], name="idx_reviews_vehicle_status")
    await db.reviews.create_index("status", name="idx_reviews_status")
    await db.reviews.create_index([("reviewDate", -1)], name="idx_reviews_date")
    
    print("Review indexes created (including unique constraint on user+booking)")
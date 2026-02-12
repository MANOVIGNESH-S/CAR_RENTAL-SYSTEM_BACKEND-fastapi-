from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from enum import Enum


class ReviewStatusEnum(str, Enum):
    approved = "approved"
    pending = "pending"
    hidden = "hidden"


class AdminResponse(BaseModel):
    message: str
    respondedBy: int
    respondedAt: datetime


class ReviewBase(BaseModel):
    rating: Decimal = Field(ge=1, le=5, max_digits=3, decimal_places=2)
    reviewText: str

    @field_validator('rating')
    def validate_rating(cls, v):
        if v < 1 or v > 5:
            raise ValueError('Rating must be between 1 and 5')
        return v


class ReviewCreate(ReviewBase):
    userId: int
    bookingId: str
    vehicleId: int
    images: Optional[List[str]] = None


class ReviewUpdate(BaseModel):
    rating: Optional[Decimal] = Field(None, ge=1, le=5)
    reviewText: Optional[str] = None
    images: Optional[List[str]] = None


class ReviewResponse(ReviewBase):
    id: str
    userId: int
    bookingId: str
    vehicleId: int
    helpfulCount: int
    images: Optional[List[str]] = None
    adminResponse: Optional[AdminResponse] = None
    reviewDate: datetime
    status: ReviewStatusEnum

    class Config:
        from_attributes = True
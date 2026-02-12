from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum
from decimal import Decimal


class DiscountTypeEnum(str, Enum):
    flat = "flat"
    percentage = "percentage"


class OfferBase(BaseModel):
    code: str = Field(max_length=30)
    icon: Optional[str] = Field(None, max_length=50)
    title: str = Field(max_length=100)
    description: str
    badgeText: Optional[str] = Field(None, max_length=100)
    badgeColor: Optional[str] = Field(None, max_length=20)
    discountType: DiscountTypeEnum
    discountValue: Decimal = Field(max_digits=10, decimal_places=2)
    minBookingAmount: Decimal = Field(default=0, max_digits=10, decimal_places=2)
    maxDiscount: Optional[Decimal] = Field(None, max_digits=10, decimal_places=2)
    validFrom: datetime
    validTo: datetime
    usageLimit: Optional[int] = None
    isActive: bool = True


class OfferCreate(OfferBase):
    pass


class OfferUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    discountValue: Optional[Decimal] = None
    minBookingAmount: Optional[Decimal] = None
    maxDiscount: Optional[Decimal] = None
    validFrom: Optional[datetime] = None
    validTo: Optional[datetime] = None
    usageLimit: Optional[int] = None
    isActive: Optional[bool] = None


class OfferResponse(OfferBase):
    id: int
    usedCount: int
    createdAt: datetime

    class Config:
        from_attributes = True


class UserOfferUsageBase(BaseModel):
    discountApplied: Decimal = Field(max_digits=10, decimal_places=2)


class UserOfferUsageCreate(UserOfferUsageBase):
    userId: int
    offerId: int
    bookingId: str


class UserOfferUsageResponse(UserOfferUsageBase):
    id: int
    userId: int
    offerId: int
    bookingId: str
    usedAt: datetime

    class Config:
        from_attributes = True
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class MembershipLevelEnum(str, Enum):
    bronze = "bronze"
    silver = "silver"
    gold = "gold"
    platinum = "platinum"


class PointsTypeEnum(str, Enum):
    earned = "earned"
    redeemed = "redeemed"


class ReferralStatusEnum(str, Enum):
    pending = "pending"
    completed = "completed"


class LoyaltyAccountBase(BaseModel):
    currentPoints: int = 0
    totalEarned: int = 0
    totalRedeemed: int = 0
    membershipLevel: MembershipLevelEnum = MembershipLevelEnum.bronze


class LoyaltyAccountCreate(BaseModel):
    userId: int
    referralCode: str = Field(max_length=20)


class LoyaltyAccountUpdate(BaseModel):
    currentPoints: Optional[int] = None
    totalEarned: Optional[int] = None
    totalRedeemed: Optional[int] = None
    membershipLevel: Optional[MembershipLevelEnum] = None
    totalReferrals: Optional[int] = None


class LoyaltyAccountResponse(LoyaltyAccountBase):
    id: int
    userId: int
    memberSince: datetime
    referralCode: str
    totalReferrals: int
    lastUpdated: Optional[datetime] = None

    class Config:
        from_attributes = True


class PointsTransactionBase(BaseModel):
    type: PointsTypeEnum
    points: int
    reason: str = Field(max_length=200)
    relatedId: Optional[str] = Field(None, max_length=50)


class PointsTransactionCreate(PointsTransactionBase):
    userId: int


class PointsTransactionResponse(PointsTransactionBase):
    id: int
    userId: int
    transactionDate: datetime

    class Config:
        from_attributes = True


class ReferralBase(BaseModel):
    refereeEmail: str = Field(max_length=100)
    referralCode: str = Field(max_length=20)


class ReferralCreate(ReferralBase):
    referrerId: int


class ReferralUpdate(BaseModel):
    signupDate: Optional[datetime] = None
    firstBookingDate: Optional[datetime] = None
    pointsEarned: Optional[int] = None
    status: Optional[ReferralStatusEnum] = None


class ReferralResponse(ReferralBase):
    id: int
    referrerId: int
    signupDate: Optional[datetime]
    firstBookingDate: Optional[datetime]
    pointsEarned: int
    status: ReferralStatusEnum

    class Config:
        from_attributes = True
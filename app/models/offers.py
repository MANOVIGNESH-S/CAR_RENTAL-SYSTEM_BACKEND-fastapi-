from sqlalchemy import Column, Integer, String, Text, Boolean, DECIMAL, Enum, TIMESTAMP, ForeignKey, Index, CheckConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base


class DiscountTypeEnum(enum.Enum):
    flat = "flat"
    percentage = "percentage"


class Offer(Base):
    __tablename__ = "offers"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    code = Column(String(30), unique=True, nullable=False, index=True)
    icon = Column(String(50), nullable=True)
    title = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    badgeText = Column(String(100), nullable=True)
    badgeColor = Column(String(20), nullable=True)
    discountType = Column(Enum(DiscountTypeEnum), nullable=False)
    discountValue = Column(DECIMAL(10, 2), nullable=False)
    minBookingAmount = Column(DECIMAL(10, 2), default=0, nullable=False)
    maxDiscount = Column(DECIMAL(10, 2), nullable=True)
    validFrom = Column(TIMESTAMP(timezone=True), nullable=False)
    validTo = Column(TIMESTAMP(timezone=True), nullable=False)
    usageLimit = Column(Integer, nullable=True)
    usedCount = Column(Integer, default=0, nullable=False)
    isActive = Column(Boolean, default=True, nullable=False, index=True)
    createdAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    
    __table_args__ = (
        Index('idx_offers_active_validity', 'isActive', 'validFrom', 'validTo'),
        CheckConstraint('"validTo" > "validFrom"', name='check_offer_validity'),
        CheckConstraint('"discountValue" > 0', name='check_discount_value_positive'),
        CheckConstraint('"usedCount" >= 0', name='check_used_count_non_negative'),
        CheckConstraint('"usageLimit" IS NULL OR "usedCount" <= "usageLimit"', name='check_usage_limit'),
    )
    
    usage = relationship("UserOfferUsage", back_populates="offer", cascade="all, delete-orphan")


class UserOfferUsage(Base):
    __tablename__ = "user_offer_usage"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    userId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    offerId = Column(Integer, ForeignKey("offers.id", ondelete="CASCADE"), nullable=False, index=True)
    bookingId = Column(String(50), ForeignKey("bookings.bookingId", ondelete="CASCADE"), nullable=False, index=True)
    discountApplied = Column(DECIMAL(10, 2), nullable=False)
    usedAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    
    __table_args__ = (
        Index('idx_offer_usage_user_offer', 'userId', 'offerId'),
        CheckConstraint('"discountApplied" >= 0', name='check_discount_applied_non_negative'),
    )
    
    user = relationship("User", back_populates="offer_usage")
    offer = relationship("Offer", back_populates="usage")
    booking = relationship("Booking", back_populates="offer_usage")
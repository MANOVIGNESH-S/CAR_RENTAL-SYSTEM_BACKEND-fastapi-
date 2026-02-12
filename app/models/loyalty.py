from sqlalchemy import Column, Integer, String, Enum, TIMESTAMP, ForeignKey, Index, CheckConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base


class MembershipLevelEnum(enum.Enum):
    bronze = "bronze"
    silver = "silver"
    gold = "gold"
    platinum = "platinum"


class PointsTypeEnum(enum.Enum):
    earned = "earned"
    redeemed = "redeemed"


class ReferralStatusEnum(enum.Enum):
    pending = "pending"
    completed = "completed"


class LoyaltyAccount(Base):
    __tablename__ = "loyalty_accounts"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    userId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    currentPoints = Column(Integer, default=0, nullable=False)
    totalEarned = Column(Integer, default=0, nullable=False)
    totalRedeemed = Column(Integer, default=0, nullable=False)
    membershipLevel = Column(Enum(MembershipLevelEnum), default=MembershipLevelEnum.bronze, nullable=False)
    memberSince = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    referralCode = Column(String(20), unique=True, nullable=False, index=True)
    totalReferrals = Column(Integer, default=0, nullable=False)
    lastUpdated = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    
    __table_args__ = (
        CheckConstraint('"currentPoints" >= 0', name='check_current_points_non_negative'),
        CheckConstraint('"totalEarned" >= "totalRedeemed"', name='check_earned_redeemed_balance'),
    )
    
    user = relationship("User", back_populates="loyalty_account")


class PointsTransaction(Base):
    __tablename__ = "points_transactions"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    userId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    type = Column(Enum(PointsTypeEnum), nullable=False, index=True)
    points = Column(Integer, nullable=False)
    reason = Column(String(200), nullable=False)
    relatedId = Column(String(50), nullable=True)
    transactionDate = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False, index=True)
    
    __table_args__ = (
        Index('idx_points_user_date', 'userId', 'transactionDate'),
        CheckConstraint('points > 0', name='check_points_positive'),
    )
    
    user = relationship("User", back_populates="points_transactions")


class Referral(Base):
    __tablename__ = "referrals"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    referrerId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    refereeEmail = Column(String(100), nullable=False, index=True)
    referralCode = Column(String(20), nullable=False, index=True)
    signupDate = Column(TIMESTAMP(timezone=True), nullable=True)
    firstBookingDate = Column(TIMESTAMP(timezone=True), nullable=True)
    pointsEarned = Column(Integer, default=0, nullable=False)
    status = Column(Enum(ReferralStatusEnum), default=ReferralStatusEnum.pending, nullable=False)
    
    __table_args__ = (
        Index('idx_referrals_code_email', 'referralCode', 'refereeEmail'),
        CheckConstraint('"pointsEarned" >= 0', name='check_referral_points_non_negative'),
    )
    
    referrer = relationship("User", foreign_keys=[referrerId], back_populates="referrals_made")
from sqlalchemy import Column, Integer, String, Boolean, Enum, Text, Date, DECIMAL, TIMESTAMP, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base


class UserStatusEnum(enum.Enum):
    active = "active"
    inactive = "inactive"
    suspended = "suspended"


class RegistrationSourceEnum(enum.Enum):
    web = "web"
    mobile = "mobile"


class GenderEnum(enum.Enum):
    male = "male"
    female = "female"
    other = "other"


class AdminStatusEnum(enum.Enum):
    active = "active"
    suspended = "suspended"


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    roleId = Column(Integer, ForeignKey("roles.id"), nullable=False, index=True)
    firstName = Column(String(50), nullable=False)
    lastName = Column(String(50), nullable=False)
    fullName = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    phone = Column(String(15), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    status = Column(Enum(UserStatusEnum), default=UserStatusEnum.active, nullable=False, index=True)
    isEmailVerified = Column(Boolean, default=False, nullable=False)
    isPhoneVerified = Column(Boolean, default=False, nullable=False)
    registrationSource = Column(Enum(RegistrationSourceEnum), default=RegistrationSourceEnum.web, nullable=False)
    createdAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    lastLoginAt = Column(TIMESTAMP(timezone=True), nullable=True)
    
    role = relationship("Role", back_populates="users")
    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    preferences = relationship("UserPreferences", back_populates="user", uselist=False, cascade="all, delete-orphan")
    documents = relationship("UserDocuments", back_populates="user", uselist=False, cascade="all, delete-orphan")
    additional_licenses = relationship("AdditionalLicense", back_populates="user", cascade="all, delete-orphan")
    bookings = relationship("Booking", back_populates="user", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="user", cascade="all, delete-orphan")
    loyalty_account = relationship("LoyaltyAccount", back_populates="user", uselist=False, cascade="all, delete-orphan")
    points_transactions = relationship("PointsTransaction", back_populates="user", cascade="all, delete-orphan")
    referrals_made = relationship("Referral", foreign_keys="[Referral.referrerId]", back_populates="referrer", cascade="all, delete-orphan")
    offer_usage = relationship("UserOfferUsage", back_populates="user", cascade="all, delete-orphan")
   


class UserProfile(Base):
    __tablename__ = "user_profiles"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    userId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    dateOfBirth = Column(Date, nullable=True)
    gender = Column(Enum(GenderEnum), nullable=True)
    address = Column(Text, nullable=True)
    occupation = Column(String(100), nullable=True)
    organization = Column(String(100), nullable=True)
    profileCompletionPercent = Column(DECIMAL(5, 2), default=0, nullable=False)
    createdAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    
    user = relationship("User", back_populates="profile")


class UserPreferences(Base):
    __tablename__ = "user_preferences"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    userId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    preferredAddress = Column(Text, nullable=True)
    emailNotifications = Column(Boolean, default=True, nullable=False)
    smsNotifications = Column(Boolean, default=True, nullable=False)
    marketingEmails = Column(Boolean, default=False, nullable=False)
    createdAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    
    user = relationship("User", back_populates="preferences")


class Admin(Base):
    __tablename__ = "admins"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    roleId = Column(Integer, ForeignKey("roles.id"), nullable=False, index=True)
    adminName = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    phone = Column(String(15), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    status = Column(Enum(AdminStatusEnum), default=AdminStatusEnum.active, nullable=False, index=True)
    lastLoginAt = Column(TIMESTAMP(timezone=True), nullable=True)
    createdAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    
    role = relationship("Role", foreign_keys=[roleId], back_populates="admins")
    created_roles = relationship("Role", foreign_keys="[Role.createdByAdminId]", back_populates="created_by_admin")
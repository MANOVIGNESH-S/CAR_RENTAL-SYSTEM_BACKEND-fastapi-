from sqlalchemy import Column, Integer, String, Date, Boolean, TIMESTAMP, Enum, ForeignKey, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base


class RelationshipEnum(enum.Enum):
    family = "family"
    friend = "friend"
    colleague = "colleague"


class UserDocuments(Base):
    __tablename__ = "user_documents"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    userId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    aadharNumber = Column(String(20), nullable=False, index=True)
    panNumber = Column(String(15), nullable=True)
    licenseNumber = Column(String(30), nullable=False, index=True)
    licenseExpiry = Column(Date, nullable=False)
    licenseVerified = Column(Boolean, default=False, nullable=False)
    aadharVerified = Column(Boolean, default=False, nullable=False)
    panVerified = Column(Boolean, default=False, nullable=False)
    lastModified = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    
    user = relationship("User", back_populates="documents")


class AdditionalLicense(Base):
    __tablename__ = "additional_licenses"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    userId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    licenseNumber = Column(String(30), nullable=False, index=True)
    licenseExpiry = Column(Date, nullable=False)
    holderName = Column(String(100), nullable=False)
    relationType = Column(Enum(RelationshipEnum), nullable=False)
    phoneNumber = Column(String(15), nullable=False, index=True)
    isVerified = Column(Boolean, default=False, nullable=False)
    addedDate = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    
    __table_args__ = (
        Index('idx_additional_licenses_check_duplicate', 'licenseNumber', 'phoneNumber', unique=True),
    )
    
    user = relationship("User", back_populates="additional_licenses")
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import date, datetime
from enum import Enum


class RelationshipEnum(str, Enum):
    family = "family"
    friend = "friend"
    colleague = "colleague"


class UserDocumentsBase(BaseModel):
    aadharNumber: str = Field(max_length=20)
    panNumber: Optional[str] = Field(None, max_length=15)
    licenseNumber: str = Field(max_length=30)
    licenseExpiry: date


class UserDocumentsCreate(UserDocumentsBase):
    userId: int


class UserDocumentsUpdate(BaseModel):
    aadharNumber: Optional[str] = Field(None, max_length=20,example="1234-5678-9012",pattern=r"^\d{4}-\d{4}-\d{4}$")
    panNumber: Optional[str] = Field(None, max_length=15,pattern=r"^[A-Z]{5}[0-9]{4}[A-Z]{1}$",example="ABCDE1234F")
    licenseNumber: Optional[str] = Field(None, max_length=30,pattern=r"^[A-Z]{2}\d{2}-\d{4}-\d{7}$",example="TN01-2020-1234567")
    licenseExpiry: Optional[date] = None


class UserDocumentsResponse(UserDocumentsBase):
    id: int
    userId: int
    licenseVerified: bool
    aadharVerified: bool
    panVerified: bool
    lastModified: Optional[datetime] = None

    class Config:
        from_attributes = True


class AdditionalLicenseBase(BaseModel):
    licenseNumber: str = Field(max_length=30,pattern=r"^[A-Z]{2}\d{2}-\d{4}-\d{7}$",example="TN01-2020-1234567")
    licenseExpiry: date
    holderName: str = Field(max_length=100)
    relationType: RelationshipEnum
    phoneNumber: str = Field(max_length=15)

    @field_validator('licenseExpiry')
    def validate_expiry(cls, v):
        if v < date.today():
            raise ValueError('License expiry date must be in the future')
        return v

    @field_validator('phoneNumber')
    def validate_phone(cls, v):
        if not v.isdigit() or len(v) < 10:
            raise ValueError('Invalid phone number format')
        return v


class AdditionalLicenseCreate(AdditionalLicenseBase):
    userId: int


class AdditionalLicenseUpdate(BaseModel):
    licenseExpiry: Optional[date] = None
    holderName: Optional[str] = Field(None, max_length=100)
    relationship: Optional[RelationshipEnum] = None
    phoneNumber: Optional[str] = Field(None, max_length=15)


class AdditionalLicenseResponse(AdditionalLicenseBase):
    id: int
    userId: int
    isVerified: bool
    addedDate: datetime

    class Config:
        from_attributes = True
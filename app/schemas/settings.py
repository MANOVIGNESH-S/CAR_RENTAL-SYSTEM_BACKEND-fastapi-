from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Dict, List, Any
from datetime import datetime


class PaymentGatewayConfig(BaseModel):
    name: str
    apiKey: str
    isActive: bool


class SocialMediaLinks(BaseModel):
    facebook: Optional[str] = None
    twitter: Optional[str] = None
    instagram: Optional[str] = None
    linkedin: Optional[str] = None


class CompanySettingsBase(BaseModel):
    companyName: str = Field(max_length=100)
    address: str
    phone: str = Field(max_length=15)
    email: EmailStr
    contact: Optional[str] = Field(None, max_length=15)
    businessHours: Optional[str] = None


class CompanySettingsCreate(CompanySettingsBase):
    socialMedia: Optional[SocialMediaLinks] = None
    paymentGateways: Optional[List[PaymentGatewayConfig]] = None
    configurations: Optional[Dict[str, Any]] = None


class CompanySettingsUpdate(BaseModel):
    companyName: Optional[str] = Field(None, max_length=100)
    address: Optional[str] = None
    phone: Optional[str] = Field(None, max_length=15)
    email: Optional[EmailStr] = None
    contact: Optional[str] = Field(None, max_length=15)
    businessHours: Optional[str] = None
    socialMedia: Optional[SocialMediaLinks] = None
    paymentGateways: Optional[List[PaymentGatewayConfig]] = None
    configurations: Optional[Dict[str, Any]] = None


class CompanySettingsResponse(CompanySettingsBase):
    socialMedia: Optional[SocialMediaLinks] = None
    paymentGateways: Optional[List[PaymentGatewayConfig]] = None
    configurations: Optional[Dict[str, Any]] = None
    updatedAt: datetime

    class Config:
        from_attributes = True
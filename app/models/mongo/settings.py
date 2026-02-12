from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Dict, List, Any
from datetime import datetime


class SocialMediaLinks(BaseModel):
    facebook: Optional[str] = Field(None, pattern=r'^https?://(www\.)?facebook\.com/.+')
    twitter: Optional[str] = Field(None, pattern=r'^https?://(www\.)?twitter\.com/.+')
    instagram: Optional[str] = Field(None, pattern=r'^https?://(www\.)?instagram\.com/.+')
    linkedin: Optional[str] = Field(None, pattern=r'^https?://(www\.)?linkedin\.com/.+')
    
    class Config:
        json_schema_extra = {
            "example": {
                "facebook": "https://facebook.com/carrental",
                "instagram": "https://instagram.com/carrental"
            }
        }


class PaymentGatewayConfig(BaseModel):
    name: str = Field(..., max_length=50)
    apiKey: str = Field(..., min_length=10, description="Encrypted in production")
    secretKey: Optional[str] = Field(None, description="Encrypted in production")
    isActive: bool = Field(default=True)
    environment: str = Field(default="sandbox", pattern=r'^(sandbox|production)$')
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Razorpay",
                "apiKey": "rzp_test_xxxxxxxxx",
                "isActive": True,
                "environment": "sandbox"
            }
        }


class CompanySettingsDocument(BaseModel):
    companyName: str = Field(..., max_length=100)
    address: str = Field(...)
    phone: str = Field(..., pattern=r'^\+?[0-9]{10,15}$')
    email: EmailStr
    contact: Optional[str] = Field(None, pattern=r'^\+?[0-9]{10,15}$')
    businessHours: Optional[str] = Field(None, description="e.g., Mon-Fri 9AM-6PM")
    socialMedia: Optional[SocialMediaLinks] = None
    paymentGateways: Optional[List[PaymentGatewayConfig]] = Field(default_factory=list)
    configurations: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        description="Flexible key-value pairs for feature flags, limits, etc."
    )
    updatedAt: datetime = Field(default_factory=datetime.utcnow)
    createdAt: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}
        json_schema_extra = {
            "example": {
                "companyName": "Premium Car Rentals",
                "address": "123 Main St, Mumbai",
                "phone": "+919876543210",
                "email": "info@carrental.com",
                "configurations": {
                    "maxBookingDays": 30,
                    "securityDepositPercent": 20,
                    "enableLoyaltyProgram": True
                }
            }
        }


async def create_settings_indexes(db):
    """Single document per company, no complex indexes needed."""
    await db.company_settings.create_index("updatedAt", name="idx_settings_updated")
    print("Settings indexes created")
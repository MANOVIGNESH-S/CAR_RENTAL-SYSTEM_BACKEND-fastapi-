from motor.motor_asyncio import AsyncIOMotorDatabase
from fastapi import HTTPException, status
from app.schemas.settings import CompanySettingsResponse, CompanySettingsUpdate
from datetime import datetime


class SettingsService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db.company_settings
    
    async def get_settings(self) -> CompanySettingsResponse:
        settings = await self.collection.find_one({})
        
        if not settings:
            default_settings = {
                "companyName": "Car Rental Company",
                "address": "Not Configured",
                "phone": "+910000000000",
                "email": "admin@example.com",
                "contact": None,
                "businessHours": "Mon-Sun 9:00 AM - 6:00 PM",
                "socialMedia": None,
                "paymentGateways": None,
                "configurations": None,
                "updatedAt": datetime.utcnow()
            }
            await self.collection.insert_one(default_settings)
            settings = default_settings
        
        settings.pop('_id', None)
        return CompanySettingsResponse(**settings)
    
    async def update_settings(self, data: CompanySettingsUpdate) -> CompanySettingsResponse:
        existing = await self.collection.find_one({})
        update_data = data.model_dump(exclude_unset=True, exclude_none=True)
        update_data['updatedAt'] = datetime.utcnow()
        
        if existing:
            await self.collection.update_one({}, {"$set": update_data})
        else:
            await self.collection.insert_one(update_data)
        
        return await self.get_settings()
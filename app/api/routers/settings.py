from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.core.database import get_mongodb
from app.core.security import require_admin
from app.schemas.settings import CompanySettingsUpdate, CompanySettingsResponse
from app.services.settings_service import SettingsService

router = APIRouter()


@router.get("/", response_model=CompanySettingsResponse)
async def get_company_settings(db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await SettingsService(db).get_settings()


@router.put("/", response_model=CompanySettingsResponse)
async def update_company_settings(data: CompanySettingsUpdate, admin = Depends(require_admin), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await SettingsService(db).update_settings(data)
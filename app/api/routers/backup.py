from fastapi import APIRouter, Depends, Query
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List
from app.core.database import get_mongodb
from app.core.security import require_admin
from app.schemas.backup import BackupCreate, BackupResponse, RestoreCreate, RestoreResponse
from app.services.backup_service import BackupService

router = APIRouter()


@router.post("/", response_model=BackupResponse, status_code=201)
async def create_backup(data: BackupCreate, admin = Depends(require_admin), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await BackupService(db).create_backup(data, admin.id)


@router.get("/", response_model=List[BackupResponse])
async def list_backups(limit: int = Query(50, le=100), admin = Depends(require_admin), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await BackupService(db).list_backups(limit)


@router.get("/{backup_id}", response_model=BackupResponse)
async def get_backup(backup_id: str, admin = Depends(require_admin), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await BackupService(db).get_backup(backup_id)


@router.delete("/{backup_id}")
async def delete_backup(backup_id: str, admin = Depends(require_admin), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await BackupService(db).delete_backup(backup_id)


@router.post("/restore", response_model=RestoreResponse, status_code=201)
async def restore_backup(data: RestoreCreate, admin = Depends(require_admin), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await BackupService(db).restore_backup(data, admin.id)


@router.get("/restores/history", response_model=List[RestoreResponse])
async def list_restores(limit: int = Query(50, le=100), admin = Depends(require_admin), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await BackupService(db).list_restores(limit)
from pydantic import BaseModel, Field
from typing import Optional, List, Union
from datetime import datetime
from enum import Enum


class OperationTypeEnum(str, Enum):
    backup = "backup"
    restore = "restore"


class BackupTypeEnum(str, Enum):
    postgres = "postgres"
    mongodb = "mongodb"
    both = "both"


class OperationStatusEnum(str, Enum):
    in_progress = "in_progress"
    completed = "completed"
    failed = "failed"


class BackupCreate(BaseModel):
    backupType: BackupTypeEnum
    tables: Optional[List[str]] = None
    notes: Optional[str] = None


class RestoreCreate(BaseModel):
    backupId: str
    restoreType: BackupTypeEnum
    notes: Optional[str] = None


class BackupResponse(BaseModel):
    id: str
    operationId: str
    backupType: BackupTypeEnum
    status: OperationStatusEnum
    url: Optional[str] = None
    filePath: Optional[Union[str, List[str]]] = None 
    size: Optional[int] = None
    tables: Optional[List[str]] = None
    performedBy: int
    startedAt: datetime
    completedAt: Optional[datetime] = None
    errorMessage: Optional[str] = None
    notes: Optional[str] = None

    class Config:
        from_attributes = True


class RestoreResponse(BaseModel):
    id: str
    operationId: str
    backupType: BackupTypeEnum
    status: OperationStatusEnum
    sourceBackupId: str
    sourceUrl: Optional[str] = None
    performedBy: int
    startedAt: datetime
    completedAt: Optional[datetime] = None
    errorMessage: Optional[str] = None
    notes: Optional[str] = None

    class Config:
        from_attributes = True


async def create_backup_indexes(db):
    await db.backups.create_index("operationId", unique=True, name="idx_backup_operation")
    await db.backups.create_index([("performedBy", 1), ("startedAt", -1)], name="idx_backup_user_time")
    await db.backups.create_index([("status", 1), ("startedAt", -1)], name="idx_backup_status_time")
    
    await db.restores.create_index("operationId", unique=True, name="idx_restore_operation")
    await db.restores.create_index([("performedBy", 1), ("startedAt", -1)], name="idx_restore_user_time")
    await db.restores.create_index("sourceBackupId", name="idx_restore_backup")
    
    print("backup & Restore indexes created")
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime
from enum import Enum


class OperationTypeEnum(str, Enum):
    backup = "backup"
    restore = "restore"


class BackupTypeEnum(str, Enum):
    full = "full"
    incremental = "incremental"
    manual = "manual"
    automated = "automated"


class OperationStatusEnum(str, Enum):
    in_progress = "in_progress"
    completed = "completed"
    failed = "failed"
    cancelled = "cancelled"


class DatabaseBackupRestoreDocument(BaseModel):
    operationId: str = Field(..., max_length=50)
    type: OperationTypeEnum = Field(...)
    backupType: Optional[BackupTypeEnum] = Field(None)
    name: str = Field(..., max_length=255)
    path: str = Field(...)
    size: Optional[int] = Field(None, ge=0)
    status: OperationStatusEnum = Field(default=OperationStatusEnum.in_progress)
    performedBy: int = Field(...)
    startedAt: datetime = Field(default_factory=datetime.utcnow)
    completedAt: Optional[datetime] = None
    duration: Optional[int] = Field(None, ge=0)
    errorMessage: Optional[str] = Field(None, max_length=1000)
    tablesIncluded: Optional[List[str]] = Field(default_factory=list)
    expiresAt: Optional[datetime] = Field(None)
    checksum: Optional[str] = Field(None)
    encryption: bool = Field(default=True)
    notes: Optional[str] = Field(None, max_length=500)
    createdAt: datetime = Field(default_factory=datetime.utcnow)
    
    @field_validator('path')
    def validate_path(cls, v):
        if not v.startswith('s3://'):
            raise ValueError('Backup path must be S3 URI (s3://bucket/path)')
        return v
    
    @field_validator('operationId')
    def validate_operation_id(cls, v):
        import re
        if not re.match(r'^(BKUP|REST)-\d{8}-\d{6}$', v):
            raise ValueError('Invalid operationId format')
        return v
    
    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}
        json_schema_extra = {
            "example": {
                "operationId": "BKUP-20251028-100149",
                "type": "backup",
                "backupType": "full",
                "name": "Daily Automated Backup",
                "path": "s3://car-rental-backups/postgres/2025-10-28/full.sql.gz",
                "performedBy": 1,
                "encryption": True
            }
        }


async def create_backup_indexes(db):
    await db.database_backup_restore.create_index(
        "operationId",
        unique=True,
        name="idx_backup_operation_unique"
    )
    
    await db.database_backup_restore.create_index(
        [("type", 1), ("status", 1), ("startedAt", -1)],
        name="idx_backup_type_status_started"
    )
    
    await db.database_backup_restore.create_index(
        [("performedBy", 1), ("startedAt", -1)],
        name="idx_backup_performer_time"
    )
    
    await db.database_backup_restore.create_index(
        "expiresAt",
        sparse=True,
        name="idx_backup_expiry"
    )
    
    await db.database_backup_restore.create_index(
        [("status", 1), ("startedAt", -1)],
        partialFilterExpression={"status": "failed"},
        name="idx_backup_failed_operations"
    )
    
    print("Backup indexes created (including retention policy support)")

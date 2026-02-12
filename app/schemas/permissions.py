from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class PermissionBase(BaseModel):
    permissionName: str = Field(max_length=100)
    module: Optional[str] = Field(None, max_length=50)
    description: Optional[str] = None


class PermissionCreate(PermissionBase):
    pass


class PermissionUpdate(BaseModel):
    permissionName: Optional[str] = Field(None, max_length=100)
    module: Optional[str] = Field(None, max_length=50)
    description: Optional[str] = None


class PermissionResponse(PermissionBase):
    id: int
    createdAt: datetime

    class Config:
        from_attributes = True


class RolePermissionBase(BaseModel):
    roleId: int
    permissionId: int


class RolePermissionCreate(RolePermissionBase):
    createdByAdminId: Optional[int] = None


class RolePermissionResponse(RolePermissionBase):
    id: int
    createdByAdminId: Optional[int] = None
    createdAt: datetime
    permission: Optional[PermissionResponse] = None

    class Config:
        from_attributes = True
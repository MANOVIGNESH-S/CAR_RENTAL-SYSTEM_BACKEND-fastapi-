from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class PermissionBase(BaseModel):
    permissionName: str = Field(max_length=100, example="users:read")
    module: Optional[str] = Field(None, max_length=50, example="Users")
    description: Optional[str] = Field(None, example="Allow reading user data")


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


class RoleBase(BaseModel):
    roleName: str = Field(max_length=50, example="manager")
    description: Optional[str] = Field(None, example="Store manager with limited access")


class RoleCreate(RoleBase):
    pass


class RoleUpdate(BaseModel):
    roleName: Optional[str] = Field(None, max_length=50)
    description: Optional[str] = None


class RoleResponse(RoleBase):
    id: int
    createdByAdminId: Optional[int]
    isSystemRole: bool
    createdAt: datetime
    updatedAt: Optional[datetime]
    
    class Config:
        from_attributes = True


class RoleWithPermissions(RoleResponse):
    permissions: List[PermissionResponse] = []
    
    class Config:
        from_attributes = True


class AssignPermissionRequest(BaseModel):
    roleId: int = Field(example=2)
    permissionId: int = Field(example=1)


class RemovePermissionRequest(BaseModel):
    roleId: int = Field(example=2)
    permissionId: int = Field(example=1)


class RolePermissionResponse(BaseModel):
    id: int
    roleId: int
    permissionId: int
    createdByAdminId: Optional[int]
    createdAt: datetime
    
    class Config:
        from_attributes = True
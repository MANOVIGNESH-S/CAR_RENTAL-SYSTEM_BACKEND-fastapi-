from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.security import require_admin
from app.schemas.rbac import *
from app.services.rbac_service import RBACService

router = APIRouter()


@router.post("/roles", response_model=RoleResponse)
def create_role(data: RoleCreate, admin = Depends(require_admin), db: Session = Depends(get_db)):
    return RBACService(db).create_role(data, admin.id)


@router.get("/roles", response_model=List[RoleResponse])
def list_roles(admin = Depends(require_admin), db: Session = Depends(get_db)):
    return RBACService(db).list_roles()


@router.get("/roles/{role_id}", response_model=RoleWithPermissions)
def get_role(role_id: int, admin = Depends(require_admin), db: Session = Depends(get_db)):
    return RBACService(db).get_role_with_permissions(role_id)


@router.put("/roles/{role_id}", response_model=RoleResponse)
def update_role(role_id: int, data: RoleUpdate, admin = Depends(require_admin), db: Session = Depends(get_db)):
    return RBACService(db).update_role(role_id, data, admin.id)


@router.delete("/roles/{role_id}")
def delete_role(role_id: int, admin = Depends(require_admin), db: Session = Depends(get_db)):
    return RBACService(db).delete_role(role_id, admin.id)


@router.post("/permissions", response_model=PermissionResponse)
def create_permission(data: PermissionCreate, admin = Depends(require_admin), db: Session = Depends(get_db)):
    return RBACService(db).create_permission(data, admin.id)


@router.get("/permissions", response_model=List[PermissionResponse])
def list_permissions(module: Optional[str] = Query(None), admin = Depends(require_admin), db: Session = Depends(get_db)):
    return RBACService(db).list_permissions(module)


@router.put("/permissions/{permission_id}", response_model=PermissionResponse)
def update_permission(permission_id: int, data: PermissionUpdate, admin = Depends(require_admin), db: Session = Depends(get_db)):
    return RBACService(db).update_permission(permission_id, data, admin.id)


@router.delete("/permissions/{permission_id}")
def delete_permission(permission_id: int, admin = Depends(require_admin), db: Session = Depends(get_db)):
    return RBACService(db).delete_permission(permission_id, admin.id)


@router.post("/role-permissions", response_model=RolePermissionResponse)
def assign_permission(data: AssignPermissionRequest, admin = Depends(require_admin), db: Session = Depends(get_db)):
    return RBACService(db).assign_permission_to_role(data, admin.id)


@router.delete("/role-permissions")
def remove_permission(data: RemovePermissionRequest, admin = Depends(require_admin), db: Session = Depends(get_db)):
    return RBACService(db).remove_permission_from_role(data.roleId, data.permissionId, admin.id)
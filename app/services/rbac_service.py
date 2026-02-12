from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.auth import Role, Permission, RolePermission
from app.schemas.rbac import (
    RoleCreate,
    RoleUpdate,
    PermissionCreate,
    PermissionUpdate,
    AssignPermissionRequest
)


class RBACService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_role(self, role_data: RoleCreate, admin_id: int):
        existing = self.db.query(Role).filter(Role.roleName == role_data.roleName.lower()).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Role already exists")
        
        new_role = Role(
            roleName=role_data.roleName.lower(),
            description=role_data.description,
            createdByAdminId=admin_id,
            isSystemRole=False
        )
        
        self.db.add(new_role)
        self.db.commit()
        self.db.refresh(new_role)
        
        return new_role
    
    def update_role(self, role_id: int, role_data: RoleUpdate, admin_id: int):
        role = self.db.query(Role).filter(Role.id == role_id).first()
        if not role:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
        
        if role.isSystemRole:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot modify system role")
        
        if role_data.roleName:
            existing = self.db.query(Role).filter(
                Role.roleName == role_data.roleName.lower(),
                Role.id != role_id
            ).first()
            if existing:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Role name already exists")
            role.roleName = role_data.roleName.lower()
        
        if role_data.description is not None:
            role.description = role_data.description
        
        self.db.commit()
        self.db.refresh(role)
        
        return role
    
    def delete_role(self, role_id: int, admin_id: int):
        role = self.db.query(Role).filter(Role.id == role_id).first()
        if not role:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
        
        if role.isSystemRole:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot delete system role")
        
        self.db.delete(role)
        self.db.commit()
        
        return {"message": f"Role '{role.roleName}' deleted successfully"}
    
    def list_roles(self):
        return self.db.query(Role).all()
    
    def get_role_with_permissions(self, role_id: int):
        role = self.db.query(Role).filter(Role.id == role_id).first()
        if not role:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
        
        permissions = self.db.query(Permission).join(RolePermission).filter(
            RolePermission.roleId == role_id
        ).all()
        
        return {
            "id": role.id,
            "roleName": role.roleName,
            "description": role.description,
            "isSystemRole": role.isSystemRole,
            "createdByAdminId": role.createdByAdminId,
            "createdAt": role.createdAt,
            "updatedAt": role.updatedAt,
            "permissions": permissions
        }
    
    def create_permission(self, permission_data: PermissionCreate, admin_id: int):
        existing = self.db.query(Permission).filter(
            Permission.permissionName == permission_data.permissionName
        ).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Permission already exists")
        
        new_permission = Permission(
            permissionName=permission_data.permissionName,
            module=permission_data.module,
            description=permission_data.description
        )
        
        self.db.add(new_permission)
        self.db.commit()
        self.db.refresh(new_permission)
        
        return new_permission
    
    def update_permission(self, permission_id: int, permission_data: PermissionUpdate, admin_id: int):
        permission = self.db.query(Permission).filter(Permission.id == permission_id).first()
        if not permission:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Permission not found")
        
        if permission_data.permissionName:
            existing = self.db.query(Permission).filter(
                Permission.permissionName == permission_data.permissionName,
                Permission.id != permission_id
            ).first()
            if existing:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Permission name already exists")
            permission.permissionName = permission_data.permissionName
        
        if permission_data.module is not None:
            permission.module = permission_data.module
        
        if permission_data.description is not None:
            permission.description = permission_data.description
        
        self.db.commit()
        self.db.refresh(permission)
        
        return permission
    
    def delete_permission(self, permission_id: int, admin_id: int):
        permission = self.db.query(Permission).filter(Permission.id == permission_id).first()
        if not permission:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Permission not found")
        
        self.db.delete(permission)
        self.db.commit()
        
        return {"message": f"Permission '{permission.permissionName}' deleted successfully"}
    
    def list_permissions(self, module: str = None):
        query = self.db.query(Permission)
        if module:
            query = query.filter(Permission.module == module)
        return query.all()
    
    def assign_permission_to_role(self, assignment: AssignPermissionRequest, admin_id: int):
        role = self.db.query(Role).filter(Role.id == assignment.roleId).first()
        if not role:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
        
        permission = self.db.query(Permission).filter(Permission.id == assignment.permissionId).first()
        if not permission:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Permission not found")
        
        existing = self.db.query(RolePermission).filter(
            RolePermission.roleId == assignment.roleId,
            RolePermission.permissionId == assignment.permissionId
        ).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Permission already assigned to this role")
        
        role_permission = RolePermission(
            roleId=assignment.roleId,
            permissionId=assignment.permissionId,
            createdByAdminId=admin_id
        )
        
        self.db.add(role_permission)
        self.db.commit()
        self.db.refresh(role_permission)
        
        return role_permission
    
    def remove_permission_from_role(self, role_id: int, permission_id: int, admin_id: int):
        role_permission = self.db.query(RolePermission).filter(
            RolePermission.roleId == role_id,
            RolePermission.permissionId == permission_id
        ).first()
        
        if not role_permission:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Permission not assigned to this role")
        
        self.db.delete(role_permission)
        self.db.commit()
        
        return {"message": "Permission removed from role successfully"}
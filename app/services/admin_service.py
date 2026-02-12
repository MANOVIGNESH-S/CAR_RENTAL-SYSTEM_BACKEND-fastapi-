from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.users import Admin, AdminStatusEnum
from app.models.auth import Role
from app.schemas.users import AdminCreate
from app.core.security import get_password_hash


class AdminService:
    def __init__(self, db: Session):
        self.db = db
    
    def register_staff(self, admin_data: AdminCreate, created_by_admin_id: int):
        if self.db.query(Admin).filter(Admin.email == admin_data.email.lower()).first():
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
        
        if self.db.query(Admin).filter(Admin.phone == admin_data.phone).first():
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Phone already registered")
        
        role = self.db.query(Role).filter(Role.id == admin_data.roleId).first()
        if not role:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
        
        new_staff = Admin(
            roleId=admin_data.roleId,
            adminName=admin_data.adminName,
            email=admin_data.email.lower(),
            phone=admin_data.phone,
            password=get_password_hash(admin_data.password),
            status=AdminStatusEnum.active
        )
        
        self.db.add(new_staff)
        self.db.commit()
        self.db.refresh(new_staff)
        
        return {
            "message": "Staff registered successfully",
            "staffId": new_staff.id,
            "email": new_staff.email
        }
    
    def list_staff(self):
        return self.db.query(Admin).all()
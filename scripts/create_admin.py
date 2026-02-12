import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.auth import Role
from app.models.users import Admin, AdminStatusEnum
from app.core.security import get_password_hash

def create_first_admin():
    db = SessionLocal()
    
    try:
        admin_role = db.query(Role).filter(Role.roleName == "admin").first()
        if not admin_role:
            admin_role = Role(
                roleName="admin",
                description="Administrator with full system access",
                isSystemRole=True
            )
            db.add(admin_role)
            db.commit()
            db.refresh(admin_role)
            print("Admin role created")
        
        existing_admin = db.query(Admin).filter(Admin.email == "admin@gmail.com").first()
        if existing_admin:
            print("Admin already exists")
            return
        
        first_admin = Admin(
            roleId=admin_role.id,
            adminName="CRS Admin",
            email="admin@gmail.com",
            phone="+919999999999",
            password=get_password_hash("Admin@123"),
            status=AdminStatusEnum.active
        )
        
        db.add(first_admin)
        db.commit()
        
      
        
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_first_admin()
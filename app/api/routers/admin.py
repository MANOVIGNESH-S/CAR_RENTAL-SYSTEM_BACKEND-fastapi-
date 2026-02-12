from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.security import require_admin
from app.schemas.users import AdminCreate, AdminResponse
from app.services.admin_service import AdminService

router = APIRouter()


@router.post("/staff")
def register_staff(data: AdminCreate, admin = Depends(require_admin), db: Session = Depends(get_db)):
    return AdminService(db).register_staff(data, admin.id)


@router.get("/staff", response_model=List[AdminResponse])
def list_staff(admin = Depends(require_admin), db: Session = Depends(get_db)):
    return AdminService(db).list_staff()
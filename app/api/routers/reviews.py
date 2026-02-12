from fastapi import APIRouter, Depends, Path, Body
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List, Optional
from app.core.database import get_mongodb
from app.core.security import require_admin, require_user, get_current_account
from app.models.users import User, Admin
from app.schemas.reviews import ReviewCreate, ReviewUpdate, ReviewResponse, ReviewStatusEnum
from app.services.review_service import ReviewService

router = APIRouter()


@router.post("/", response_model=ReviewResponse, status_code=201)
async def create_review(data: ReviewCreate, user = Depends(require_user), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    data.userId = user.id
    return await ReviewService(db).create_review(data)


@router.get("/vehicle/{vehicle_id}", response_model=List[ReviewResponse])
async def get_vehicle_reviews(vehicle_id: int, status: Optional[ReviewStatusEnum] = ReviewStatusEnum.approved, db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await ReviewService(db).get_reviews_by_vehicle(vehicle_id, status)


@router.get("/my-reviews", response_model=List[ReviewResponse])
async def get_my_reviews(user = Depends(require_user), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await ReviewService(db).get_reviews_by_user(user.id)


@router.get("/{review_id}", response_model=ReviewResponse)
async def get_review(review_id: str, db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await ReviewService(db).get_review_by_id(review_id)


@router.put("/{review_id}", response_model=ReviewResponse)
async def update_review(review_id: str, data: ReviewUpdate, user = Depends(require_user), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await ReviewService(db).update_review(review_id, data, user.id)


@router.delete("/{review_id}")
async def delete_review(review_id: str, user = Depends(require_user), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await ReviewService(db).delete_review(review_id, user.id)


@router.patch("/{review_id}/helpful", response_model=ReviewResponse)
async def mark_helpful(review_id: str, db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await ReviewService(db).mark_helpful(review_id)


@router.get("/admin/pending", response_model=List[ReviewResponse])
async def get_pending_reviews(admin = Depends(require_admin), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await ReviewService(db).get_pending_reviews()


@router.patch("/{review_id}/approve", response_model=ReviewResponse)
async def approve_review(review_id: str, admin = Depends(require_admin), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await ReviewService(db).approve_review(review_id, admin.id)


@router.patch("/{review_id}/hide", response_model=ReviewResponse)
async def hide_review(review_id: str, admin = Depends(require_admin), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await ReviewService(db).hide_review(review_id, admin.id)


@router.post("/{review_id}/admin-response", response_model=ReviewResponse)
async def add_admin_response(review_id: str, message: str = Body(..., embed=True), admin = Depends(require_admin), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await ReviewService(db).add_admin_response(review_id, message, admin.id)
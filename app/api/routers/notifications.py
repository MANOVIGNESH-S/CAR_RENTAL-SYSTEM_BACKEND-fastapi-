from fastapi import APIRouter, Depends, Query
from motor.motor_asyncio import AsyncIOMotorDatabase
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db, get_mongo_db
from app.core.security import require_admin, require_user
from app.services.notification_service import NotificationService
from app.schemas.notifications import NotificationResponse

router = APIRouter()


@router.get("/my-notifications", response_model=List[dict])
async def get_my_notifications(
    unread_only: bool = Query(False, description="Show only unread notifications"),
    limit: int = Query(50, ge=1, le=100, description="Number of notifications"),
    user = Depends(require_user),
    mongo_db = Depends(get_mongo_db),
    pg_db: Session = Depends(get_db)
):
    """Get current user's notifications"""
    service = NotificationService(mongo_db, pg_db)
    return await service.get_user_notifications(user.id, unread_only, limit)


@router.get("/unread-count")
async def get_unread_count(
    user = Depends(require_user),
    mongo_db = Depends(get_mongo_db)
):
    """Get unread notification count (for badge)"""
    service = NotificationService(mongo_db)
    count = await service.get_unread_count(user.id)
    return {"count": count}


@router.patch("/{notification_id}/read")
async def mark_as_read(
    notification_id: str,
    user = Depends(require_user),
    mongo_db = Depends(get_mongo_db)
):
    """Mark notification as read"""
    service = NotificationService(mongo_db)
    return await service.mark_as_read(notification_id, user.id)


@router.post("/mark-all-read")
async def mark_all_as_read(
    user = Depends(require_user),
    mongo_db = Depends(get_mongo_db)
):
    """Mark all notifications as read"""
    service = NotificationService(mongo_db)
    return await service.mark_all_as_read(user.id)


@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: str,
    user = Depends(require_user),
    mongo_db = Depends(get_mongo_db)
):
    """Delete notification"""
    service = NotificationService(mongo_db)
    return await service.delete_notification(notification_id, user.id)


@router.post("/broadcast")
async def broadcast_notification(
    title: str = Query(..., description="Notification title"),
    message: str = Query(..., description="Notification message"),
    admin = Depends(require_admin),
    mongo_db = Depends(get_mongo_db)
):
    """Admin: Broadcast notification to all connected users"""
    service = NotificationService(mongo_db)
    return await service.broadcast_notification(title, message)


@router.post("/send")
async def send_notification(
    user_id: int = Query(..., description="Target user ID"),
    notification_type: str = Query(..., description="Notification type"),
    title: str = Query(..., description="Title"),
    message: str = Query(..., description="Message"),
    admin = Depends(require_admin),
    mongo_db = Depends(get_mongo_db),
    pg_db: Session = Depends(get_db)
):
    """Admin: Send notification to specific user"""
    service = NotificationService(mongo_db, pg_db)
    return await service.create_notification(
        user_id=user_id,
        notification_type=notification_type,
        title=title,
        message=message,
        send_websocket=True
    )
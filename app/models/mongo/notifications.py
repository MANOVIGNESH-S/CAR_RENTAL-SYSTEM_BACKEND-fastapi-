from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class NotificationDocument(BaseModel):
    userId: Optional[int] = Field(None, description="Null for broadcast notifications")
    type: str = Field(..., max_length=50, description="booking_confirmed, payment_failed, etc.")
    title: str = Field(..., max_length=200)
    message: str = Field(...)
    isRead: bool = Field(default=False)
    metadata: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        description="Extra data like bookingId, vehicleId, deeplink URL"
    )
    subject: Optional[str] = Field(None, max_length=200, description="For email notifications")
    recipients: Optional[str] = Field(None, max_length=100, description="all_users, premium_users, etc.")
    sentDate: Optional[datetime] = None
    status: Optional[str] = Field(None, max_length=20, description="sent, failed, pending")
    openRate: Optional[str] = Field(None, max_length=10, description="45.2%")
    createdAt: datetime = Field(default_factory=datetime.utcnow)
    readAt: Optional[datetime] = None
    
    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}
        json_schema_extra = {
            "example": {
                "userId": 123,
                "type": "booking_confirmed",
                "title": "Booking Confirmed!",
                "message": "Your booking #BK123 is confirmed.",
                "metadata": {
                    "bookingId": "BK123",
                    "deeplink": "app://booking/BK123"
                }
            }
        }


async def create_notification_indexes(db):
    await db.notifications.create_index([("userId", 1), ("createdAt", -1)], name="idx_notifications_user_created")
    await db.notifications.create_index([("userId", 1), ("isRead", 1)], name="idx_notifications_user_read")
    await db.notifications.create_index("type", name="idx_notifications_type")
    await db.notifications.create_index("createdAt", name="idx_notifications_created")
    
    await db.notifications.create_index(
        "readAt",
        expireAfterSeconds=2592000,  # 30 days
        partialFilterExpression={"isRead": True},
        name="idx_notifications_ttl"
    )
    
    print("Notification indexes created (including TTL for read notifications)")
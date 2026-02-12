from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class NotificationBase(BaseModel):
    type: str = Field(max_length=50)
    title: str = Field(max_length=200)
    message: str


class NotificationCreate(NotificationBase):
    userId: Optional[int] = None
    metadata: Optional[Dict[str, Any]] = None
    subject: Optional[str] = Field(None, max_length=200)
    recipients: Optional[str] = Field(None, max_length=100)


class NotificationUpdate(BaseModel):
    isRead: Optional[bool] = None


class NotificationResponse(NotificationBase):
    id: str
    userId: Optional[int] = None
    isRead: bool
    metadata: Optional[Dict[str, Any]] = None
    subject: Optional[str] = None
    recipients: Optional[str] = None
    sentDate: Optional[datetime] = None
    status: Optional[str] = None
    openRate: Optional[str] = None
    createdAt: datetime
    readAt: Optional[datetime] = None

    class Config:
        from_attributes = True
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class TicketPriorityEnum(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class TicketStatusEnum(str, Enum):
    open = "open"
    in_progress = "in_progress"
    resolved = "resolved"
    closed = "closed"


class ResponderTypeEnum(str, Enum):
    user = "user"
    admin = "admin"


class SupportTicketBase(BaseModel):
    category: str = Field(max_length=50)
    subject: str = Field(max_length=200)
    description: str
    priority: TicketPriorityEnum = TicketPriorityEnum.medium


class SupportTicketCreate(SupportTicketBase):
    userId: int
    attachments: Optional[List[str]] = None
    tags: Optional[List[str]] = None


class SupportTicketUpdate(BaseModel):
    category: Optional[str] = Field(None, max_length=50)
    subject: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = None
    priority: Optional[TicketPriorityEnum] = None
    status: Optional[TicketStatusEnum] = None
    assignedTo: Optional[int] = None


class SupportTicketResponse(SupportTicketBase):
    id: str
    ticketId: str
    userId: int
    status: TicketStatusEnum
    attachments: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    assignedTo: Optional[int] = None
    createdAt: datetime
    resolvedAt: Optional[datetime] = None

    class Config:
        from_attributes = True


class SupportResponseBase(BaseModel):
    message: str


class SupportResponseCreate(SupportResponseBase):
    ticketId: str
    responderId: int
    responderType: ResponderTypeEnum
    attachments: Optional[List[str]] = None
    isInternal: bool = False


class SupportResponseResponse(SupportResponseBase):
    id: str
    ticketId: str
    responderId: int
    responderType: ResponderTypeEnum
    attachments: Optional[List[str]] = None
    isInternal: bool
    sentAt: datetime

    class Config:
        from_attributes = True
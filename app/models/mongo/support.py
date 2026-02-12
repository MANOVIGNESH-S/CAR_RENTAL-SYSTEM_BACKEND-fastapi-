from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime
from enum import Enum


class TicketPriorityEnum(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class TicketStatusEnum(str, Enum):
    open = "open"
    in_progress = "in_progress"
    awaiting_customer = "awaiting_customer"
    resolved = "resolved"
    closed = "closed"
    reopened = "reopened"


class ResponderTypeEnum(str, Enum):
    user = "user"
    admin = "admin"
    system = "system"


class SupportTicketDocument(BaseModel):
    ticketId: str = Field(..., max_length=30)
    userId: int = Field(...)
    category: str = Field(..., max_length=50)
    subject: str = Field(..., max_length=200)
    description: str = Field(..., min_length=10)
    priority: TicketPriorityEnum = Field(default=TicketPriorityEnum.medium)
    status: TicketStatusEnum = Field(default=TicketStatusEnum.open)
    attachments: Optional[List[str]] = Field(default_factory=list, max_items=10)
    tags: Optional[List[str]] = Field(default_factory=list, max_items=20)
    assignedTo: Optional[int] = Field(None)
    slaDeadline: Optional[datetime] = Field(None)
    firstResponseAt: Optional[datetime] = Field(None)
    createdAt: datetime = Field(default_factory=datetime.utcnow)
    resolvedAt: Optional[datetime] = None
    closedAt: Optional[datetime] = None
    reopenedCount: int = Field(default=0, ge=0)

    @field_validator('attachments')
    def validate_attachments(cls, v):
        if v:
            for url in v:
                if not url.startswith(('https://s3.', 'https://cdn.')):
                    raise ValueError(f'Attachment must be S3/CDN URL: {url}')
                allowed_extensions = ('.pdf', '.jpg', '.jpeg', '.png', '.txt')
                if not any(url.lower().endswith(ext) for ext in allowed_extensions):
                    raise ValueError(f'Invalid file type in URL: {url}')
        return v

    @field_validator('tags')
    def validate_tags(cls, v):
        if v:
            v = list(set([tag.strip().lower() for tag in v if tag.strip()]))
        return v

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}
        json_schema_extra = {
            "example": {
                "ticketId": "TCKT-20251028-001",
                "userId": 123,
                "category": "billing",
                "subject": "Refund not received",
                "description": "I cancelled booking BK123 but refund not credited to my account.",
                "priority": "high",
                "tags": ["refund", "payment"]
            }
        }


class SupportResponseDocument(BaseModel):
    ticketId: str = Field(..., max_length=30)
    responderId: int = Field(...)
    responderType: ResponderTypeEnum = Field(...)
    message: str = Field(..., min_length=1, max_length=5000)
    attachments: Optional[List[str]] = Field(default_factory=list, max_items=5)
    isInternal: bool = Field(default=False)
    sentAt: datetime = Field(default_factory=datetime.utcnow)
    editedAt: Optional[datetime] = Field(None)

    @field_validator('message')
    def validate_message(cls, v):
        import re
        if re.search(r'<script|javascript:', v, re.IGNORECASE):
            raise ValueError('HTML/JS not allowed in messages')
        return v.strip()

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}


async def create_support_indexes(db):
    await db.support_tickets.create_index("ticketId", unique=True, name="idx_tickets_id_unique")
    await db.support_tickets.create_index([("userId", 1), ("createdAt", -1)], name="idx_tickets_user_created")
    await db.support_tickets.create_index([("assignedTo", 1), ("status", 1)], sparse=True, name="idx_tickets_assigned_status")
    await db.support_tickets.create_index(
        [("slaDeadline", 1), ("status", 1)],
        partialFilterExpression={"status": {"$in": ["open", "in_progress"]}},
        name="idx_tickets_sla_monitoring"
    )
    await db.support_tickets.create_index([("category", 1), ("priority", 1)], name="idx_tickets_category_priority")
    await db.support_tickets.create_index(
        [("subject", "text"), ("description", "text")],
        name="idx_tickets_fulltext_search",
        default_language="english"
    )
    await db.support_responses.create_index([("ticketId", 1), ("sentAt", 1)], name="idx_responses_ticket_time")
    await db.support_responses.create_index("responderId", name="idx_responses_responder")
    await db.support_responses.create_index([("ticketId", 1), ("isInternal", 1)], name="idx_responses_ticket_internal")
    print("Support indexes created (including text search and SLA monitoring)")

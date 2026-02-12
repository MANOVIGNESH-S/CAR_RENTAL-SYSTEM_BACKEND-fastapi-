from fastapi import APIRouter, Depends, Query, Body
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List, Optional
from app.core.database import get_mongodb
from app.core.security import require_admin, require_user, get_current_account
from app.models.users import User, Admin
from app.schemas.support import (
    SupportTicketCreate, SupportTicketUpdate, SupportTicketResponse,
    SupportResponseCreate, SupportResponseResponse,
    TicketStatusEnum, ResponderTypeEnum
)
from app.services.support_service import SupportService

router = APIRouter()


@router.post("/tickets", response_model=SupportTicketResponse, status_code=201)
async def create_ticket(data: SupportTicketCreate, user = Depends(require_user), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    data.userId = user.id
    return await SupportService(db).create_ticket(data)


@router.get("/tickets/my", response_model=List[SupportTicketResponse])
async def get_my_tickets(user = Depends(require_user), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await SupportService(db).get_user_tickets(user.id)


@router.get("/tickets/{ticket_id}", response_model=SupportTicketResponse)
async def get_ticket(ticket_id: str, account = Depends(get_current_account), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    ticket = await SupportService(db).get_ticket_by_id(ticket_id)
    if isinstance(account, User) and ticket.userId != account.id:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Not your ticket")
    return ticket


@router.put("/tickets/{ticket_id}", response_model=SupportTicketResponse)
async def update_ticket(ticket_id: str, data: SupportTicketUpdate, account = Depends(get_current_account), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    is_admin = isinstance(account, Admin)
    return await SupportService(db).update_ticket(ticket_id, data, is_admin)


@router.get("/tickets", response_model=List[SupportTicketResponse])
async def get_all_tickets(status: Optional[TicketStatusEnum] = None, admin = Depends(require_admin), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await SupportService(db).get_all_tickets(status)


@router.patch("/tickets/{ticket_id}/assign", response_model=SupportTicketResponse)
async def assign_ticket(ticket_id: str, admin_id: int = Query(...), admin = Depends(require_admin), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await SupportService(db).assign_ticket(ticket_id, admin_id)


@router.patch("/tickets/{ticket_id}/close", response_model=SupportTicketResponse)
async def close_ticket(ticket_id: str, admin = Depends(require_admin), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    return await SupportService(db).close_ticket(ticket_id)


@router.post("/responses", response_model=SupportResponseResponse, status_code=201)
async def add_response(
    ticketId: str = Body(...),
    message: str = Body(...),
    attachments: Optional[List[str]] = Body(None),
    isInternal: bool = Body(False),
    account = Depends(get_current_account),
    db: AsyncIOMotorDatabase = Depends(get_mongodb)
):
    """
    Add response to ticket
    
    Request body:
    {
      "ticketId": "TCKT20251030154941",
      "message": "Your message here",
      "attachments": [],
      "isInternal": false
    }
    """
    data = SupportResponseCreate(
        ticketId=ticketId,
        responderId=account.id,
        responderType=ResponderTypeEnum.admin if isinstance(account, Admin) else ResponderTypeEnum.user,
        message=message,
        attachments=attachments,
        isInternal=isInternal
    )
    return await SupportService(db).add_response(data)


@router.get("/tickets/{ticket_id}/responses", response_model=List[SupportResponseResponse])
async def get_ticket_responses(ticket_id: str, account = Depends(get_current_account), db: AsyncIOMotorDatabase = Depends(get_mongodb)):
    include_internal = isinstance(account, Admin)
    return await SupportService(db).get_ticket_responses(ticket_id, include_internal)
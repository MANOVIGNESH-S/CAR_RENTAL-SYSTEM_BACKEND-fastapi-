from motor.motor_asyncio import AsyncIOMotorDatabase
from fastapi import HTTPException, status
from app.schemas.support import (
    SupportTicketCreate, SupportTicketUpdate, SupportTicketResponse,
    SupportResponseCreate, SupportResponseResponse,
    TicketStatusEnum, ResponderTypeEnum
)
from datetime import datetime
from bson import ObjectId
from typing import List, Optional


class SupportService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.tickets = db.support_tickets
        self.responses = db.support_responses
    
    def _generate_ticket_id(self) -> str:
        timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
        return f"TCKT{timestamp}"
    
    async def create_ticket(self, data: SupportTicketCreate) -> SupportTicketResponse:
        ticket_doc = {
            "ticketId": self._generate_ticket_id(),
            "userId": data.userId,
            "category": data.category,
            "subject": data.subject,
            "description": data.description,
            "priority": data.priority.value,
            "status": TicketStatusEnum.open.value,
            "attachments": data.attachments or [],
            "tags": data.tags or [],
            "assignedTo": None,
            "createdAt": datetime.utcnow(),
            "resolvedAt": None
        }
        
        result = await self.tickets.insert_one(ticket_doc)
        ticket_doc['id'] = str(result.inserted_id)
        ticket_doc.pop('_id')
        
        return SupportTicketResponse(**ticket_doc)
    
    async def get_ticket_by_id(self, ticket_id: str) -> SupportTicketResponse:
        if ObjectId.is_valid(ticket_id):
            ticket = await self.tickets.find_one({"_id": ObjectId(ticket_id)})
        else:
            ticket = await self.tickets.find_one({"ticketId": ticket_id})
        
        if not ticket:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
        
        ticket['id'] = str(ticket.pop('_id'))
        return SupportTicketResponse(**ticket)
    
    async def get_user_tickets(self, user_id: int) -> List[SupportTicketResponse]:
        cursor = self.tickets.find({"userId": user_id}).sort("createdAt", -1)
        tickets = []
        
        async for ticket in cursor:
            ticket['id'] = str(ticket.pop('_id'))
            tickets.append(SupportTicketResponse(**ticket))
        
        return tickets
    
    async def get_all_tickets(self, status_filter: Optional[TicketStatusEnum] = None) -> List[SupportTicketResponse]:
        query = {}
        if status_filter:
            query["status"] = status_filter.value
        
        cursor = self.tickets.find(query).sort("createdAt", -1)
        tickets = []
        
        async for ticket in cursor:
            ticket['id'] = str(ticket.pop('_id'))
            tickets.append(SupportTicketResponse(**ticket))
        
        return tickets
    
    async def update_ticket(self, ticket_id: str, data: SupportTicketUpdate, is_admin: bool = False) -> SupportTicketResponse:
        ticket = await self.get_ticket_by_id(ticket_id)
        
        update_data = data.model_dump(exclude_unset=True, exclude_none=True)
        
        if 'status' in update_data:
            update_data['status'] = update_data['status'].value
            if update_data['status'] == TicketStatusEnum.resolved.value:
                update_data['resolvedAt'] = datetime.utcnow()
        
        if 'priority' in update_data:
            update_data['priority'] = update_data['priority'].value
        
        if ObjectId.is_valid(ticket_id):
            await self.tickets.update_one({"_id": ObjectId(ticket_id)}, {"$set": update_data})
        else:
            await self.tickets.update_one({"ticketId": ticket_id}, {"$set": update_data})
        
        return await self.get_ticket_by_id(ticket_id)
    
    async def assign_ticket(self, ticket_id: str, admin_id: int) -> SupportTicketResponse:
        update_data = {
            "assignedTo": admin_id,
            "status": TicketStatusEnum.in_progress.value
        }
        
        if ObjectId.is_valid(ticket_id):
            await self.tickets.update_one({"_id": ObjectId(ticket_id)}, {"$set": update_data})
        else:
            await self.tickets.update_one({"ticketId": ticket_id}, {"$set": update_data})
        
        return await self.get_ticket_by_id(ticket_id)
    
    async def close_ticket(self, ticket_id: str) -> SupportTicketResponse:
        update_data = {
            "status": TicketStatusEnum.closed.value,
            "resolvedAt": datetime.utcnow()
        }
        
        if ObjectId.is_valid(ticket_id):
            await self.tickets.update_one({"_id": ObjectId(ticket_id)}, {"$set": update_data})
        else:
            await self.tickets.update_one({"ticketId": ticket_id}, {"$set": update_data})
        
        return await self.get_ticket_by_id(ticket_id)
    
    async def add_response(self, data: SupportResponseCreate) -> SupportResponseResponse:
        ticket = await self.get_ticket_by_id(data.ticketId)
        
        response_doc = {
            "ticketId": ticket.ticketId,
            "responderId": data.responderId,
            "responderType": data.responderType.value,
            "message": data.message,
            "attachments": data.attachments or [],
            "isInternal": data.isInternal,
            "sentAt": datetime.utcnow()
        }
        
        result = await self.responses.insert_one(response_doc)
        response_doc['id'] = str(result.inserted_id)
        response_doc.pop('_id')
        
        return SupportResponseResponse(**response_doc)
    
    async def get_ticket_responses(self, ticket_id: str, include_internal: bool = False) -> List[SupportResponseResponse]:
        ticket = await self.get_ticket_by_id(ticket_id)
        
        query = {"ticketId": ticket.ticketId}
        if not include_internal:
            query["isInternal"] = False
        
        cursor = self.responses.find(query).sort("sentAt", 1)
        responses = []
        
        async for response in cursor:
            response['id'] = str(response.pop('_id'))
            responses.append(SupportResponseResponse(**response))
        
        return responses
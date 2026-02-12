from motor.motor_asyncio import AsyncIOMotorDatabase
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.users import User
from app.schemas.notifications import NotificationCreate
from app.websocket.manager import manager
from datetime import datetime
from typing import List, Optional, Dict, Any
from bson import ObjectId
from app.core.config import settings


class NotificationService:
    def __init__(self, db: AsyncIOMotorDatabase, postgres_db: Session = None):
        self.db = db
        self.postgres_db = postgres_db
        self.notifications = db.notifications
    
    def _get_user(self, user_id: int) -> Optional[User]:
        if not self.postgres_db:
            return None
        return self.postgres_db.query(User).filter(User.id == user_id).first()
    
    async def create_notification(
        self,
        user_id: Optional[int],
        notification_type: str,
        title: str,
        message: str,
        metadata: Optional[Dict[str, Any]] = None,
        send_websocket: bool = True
    ) -> Dict[str, Any]:
        notification_data = {
            "userId": user_id,
            "type": notification_type,
            "title": title,
            "message": message,
            "isRead": False,
            "metadata": metadata or {},
            "subject": None,
            "recipients": None,
            "sentDate": datetime.utcnow() if send_websocket else None,
            "status": "sent" if send_websocket else "pending",
            "openRate": None,
            "createdAt": datetime.utcnow(),
            "readAt": None
        }
        
        result = await self.notifications.insert_one(notification_data)
        notification_data['id'] = str(result.inserted_id)
        notification_data.pop('_id', None)
        
        if send_websocket and settings.NOTIFICATION_WEBSOCKET_ENABLED:
            if user_id:
                await manager.send_personal_notification(user_id, notification_data)
            else:
                await manager.broadcast_notification(notification_data)
        
        print(f"Notification created: {notification_type} -> User {user_id}")
        return notification_data
    
    async def notify_payment_success(
        self,
        payment_id: str,
        booking_id: str,
        user_id: int,
        amount: float
    ):
        user = self._get_user(user_id)
        if not user:
            print(f"User {user_id} not found")
            return
        
        print(f"Preparing notifications for user {user_id} ({user.email})")
        
        if settings.NOTIFICATION_WEBSOCKET_ENABLED:
            await self.create_notification(
                user_id=user_id,
                notification_type="payment_success",
                title="Payment Successful",
                message=f"Payment of ₹{amount:.2f} received for booking {booking_id}",
                metadata={
                    "paymentId": payment_id,
                    "bookingId": booking_id,
                    "amount": amount,
                    "deeplink": f"{settings.FRONTEND_URL}/bookings/{booking_id}"
                },
                send_websocket=True
            )
        
        if settings.NOTIFICATION_EMAIL_ENABLED:
            if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
                print(f"⚠️ Email enabled but SMTP not configured")
            else:
                try:
                    from app.services.email_service import EmailService
                    email_service = EmailService()
                    
                    await email_service.send_payment_success_email(
                        to_email=user.email,
                        user_name=user.fullName,
                        payment_id=payment_id,
                        booking_id=booking_id,
                        amount=amount,
                        payment_method="Online",
                        transaction_id=payment_id,
                        payment_date=datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                        deeplink=f"{settings.FRONTEND_URL}/bookings/{booking_id}"
                    )
                    print(f"Email sent to {user.email}")
                except Exception as e:
                    print(f" Email error: {e}")
    
    async def notify_payment_failed(
        self,
        booking_id: str,
        user_id: int,
        amount: float,
        reason: str
    ):
        user = self._get_user(user_id)
        if not user:
            return
        
        if settings.NOTIFICATION_WEBSOCKET_ENABLED:
            await self.create_notification(
                user_id=user_id,
                notification_type="payment_failed",
                title="Payment Failed",
                message=f"Payment of ₹{amount:.2f} failed. Reason: {reason}",
                metadata={
                    "bookingId": booking_id,
                    "amount": amount,
                    "reason": reason
                },
                send_websocket=True
            )
        
        if settings.NOTIFICATION_EMAIL_ENABLED and settings.SMTP_USER:
            try:
                from app.services.email_service import EmailService
                email_service = EmailService()
                
                await email_service.send_payment_failed_email(
                    to_email=user.email,
                    user_name=user.fullName,
                    booking_id=booking_id,
                    amount=amount,
                    reason=reason,
                    deeplink=f"{settings.FRONTEND_URL}/bookings/{booking_id}"
                )
            except Exception as e:
                print(f" Email error: {e}")
    
    async def notify_booking_confirmed(
        self,
        booking_id: str,
        user_id: int,
        vehicle_name: str,
        start_date: str,
        total_amount: float
    ):
        user = self._get_user(user_id)
        if not user:
            return
        
        if settings.NOTIFICATION_WEBSOCKET_ENABLED:
            await self.create_notification(
                user_id=user_id,
                notification_type="booking_confirmed",
                title="Booking Confirmed",
                message=f"Your booking for {vehicle_name} has been confirmed",
                metadata={
                    "bookingId": booking_id,
                    "vehicleName": vehicle_name,
                    "startDate": start_date,
                    "totalAmount": total_amount
                },
                send_websocket=True
            )
        
        if settings.NOTIFICATION_EMAIL_ENABLED and settings.SMTP_USER:
            try:
                from app.services.email_service import EmailService
                email_service = EmailService()
                
                await email_service.send_booking_confirmed_email(
                    to_email=user.email,
                    user_name=user.fullName,
                    booking_id=booking_id,
                    vehicle_name=vehicle_name,
                    start_date=start_date,
                    total_amount=total_amount,
                    deeplink=f"{settings.FRONTEND_URL}/bookings/{booking_id}"
                )
            except Exception as e:
                print(f" Email error: {e}")
    
    async def notify_booking_cancelled(
        self,
        booking_id: str,
        user_id: int,
        refund_amount: float
    ):
        user = self._get_user(user_id)
        if not user:
            return
        
        if settings.NOTIFICATION_WEBSOCKET_ENABLED:
            await self.create_notification(
                user_id=user_id,
                notification_type="booking_cancelled",
                title="Booking Cancelled",
                message=f"Booking {booking_id} cancelled. Refund: ₹{refund_amount:.2f}",
                metadata={
                    "bookingId": booking_id,
                    "refundAmount": refund_amount
                },
                send_websocket=True
            )
        
        if settings.NOTIFICATION_EMAIL_ENABLED and settings.SMTP_USER:
            try:
                from app.services.email_service import EmailService
                email_service = EmailService()
                
                await email_service.send_booking_cancelled_email(
                    to_email=user.email,
                    user_name=user.fullName,
                    booking_id=booking_id,
                    refund_amount=refund_amount,
                    cancellation_reason="User requested",
                    deeplink=f"{settings.FRONTEND_URL}/bookings/{booking_id}"
                )
            except Exception as e:
                print(f" Email error: {e}")
    
    async def get_user_notifications(self, user_id: int, unread_only: bool = False, limit: int = 50):
        query = {"userId": user_id}
        if unread_only:
            query["isRead"] = False
        
        cursor = self.notifications.find(query).sort("createdAt", -1).limit(limit)
        notifications = []
        
        async for notif in cursor:
            notif['id'] = str(notif.pop('_id'))
            notifications.append(notif)
        
        return notifications
    
    async def mark_as_read(self, notification_id: str, user_id: int):
        if not ObjectId.is_valid(notification_id):
            raise HTTPException(status_code=400, detail="Invalid notification ID")
        
        result = await self.notifications.update_one(
            {"_id": ObjectId(notification_id), "userId": user_id},
            {"$set": {"isRead": True, "readAt": datetime.utcnow()}}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Notification not found")
        
        notif = await self.notifications.find_one({"_id": ObjectId(notification_id)})
        notif['id'] = str(notif.pop('_id'))
        return notif
    
    async def mark_all_as_read(self, user_id: int):
        result = await self.notifications.update_many(
            {"userId": user_id, "isRead": False},
            {"$set": {"isRead": True, "readAt": datetime.utcnow()}}
        )
        return {"updated_count": result.modified_count}
    
    async def delete_notification(self, notification_id: str, user_id: int):
        if not ObjectId.is_valid(notification_id):
            raise HTTPException(status_code=400, detail="Invalid notification ID")
        
        result = await self.notifications.delete_one({
            "_id": ObjectId(notification_id),
            "userId": user_id
        })
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Notification not found")
        
        return {"message": "Notification deleted"}
    
    async def get_unread_count(self, user_id: int) -> int:
        return await self.notifications.count_documents({
            "userId": user_id,
            "isRead": False
        })
    
    async def broadcast_notification(self, title: str, message: str):
        return await self.create_notification(
            user_id=None,
            notification_type="broadcast",
            title=title,
            message=message,
            send_websocket=True
        )
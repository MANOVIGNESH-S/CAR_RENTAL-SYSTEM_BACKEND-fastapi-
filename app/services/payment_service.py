from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from fastapi import HTTPException, status
from app.core.config import settings
from app.models.payments import Payment
from app.models.bookings import Booking
from app.models.users import User
from app.schemas.payments import (
    PaymentCreate, PaymentUpdate, PaymentStatusEnum, PaymentTypeEnum
)
from datetime import datetime
from decimal import Decimal
from typing import Optional
import uuid
import math


class PaymentService:
    def __init__(self, db: Session):
        self.db = db
    
    
    def _generate_payment_id(self) -> str:
        """Generate unique payment ID"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        random_part = str(uuid.uuid4().hex)[:6].upper()
        return f"PAY{timestamp}{random_part}"
    
    
    def create_payment(self, data: PaymentCreate, current_user_id: int):
        """Create new payment record"""
        
        print(f"   Creating payment:")
        print(f"   Booking ID: {data.bookingId}")
        print(f"   Payment Type: {data.paymentType}")
        print(f"   Payment Type Value: {data.paymentType.value if data.paymentType else 'None'}")
        print(f"   Amount: ₹{data.amount}")
        
        # Verify booking exists
        booking = self.db.query(Booking).filter(Booking.bookingId == data.bookingId).first()
        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Booking {data.bookingId} not found"
            )
        
        # Verify user matches booking
        if booking.userId != data.userId:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID does not match booking user"
            )
        
       
        print(f" Checking if initial payment: {data.paymentType == PaymentTypeEnum.initial}")
        
        if data.paymentType == PaymentTypeEnum.initial:
            print("This is an INITIAL payment - checking for duplicates...")
            
            existing = self.db.query(Payment).filter(
                Payment.bookingId == data.bookingId,
                Payment.paymentType == PaymentTypeEnum.initial,
                Payment.paymentStatus == PaymentStatusEnum.paid
            ).first()
            
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Initial payment already completed for booking {data.bookingId}"
                )
            
            # Verify amount matches booking total
            if data.amount != booking.totalAmount:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Payment amount (₹{data.amount}) does not match booking total (₹{booking.totalAmount})"
                )
            
            # Split into rental and deposit
            data.depositAmount = booking.securityDeposit
            data.rentalAmount = data.amount + booking.securityDeposit
        
        else:
            print(f"This is a {data.paymentType.value.upper()} payment - skipping duplicate check")
        
        # Generate payment ID
        payment_id = self._generate_payment_id()
        
        # Create payment
        payment = Payment(
            paymentId=payment_id,
            bookingId=data.bookingId,
            userId=data.userId,
            amount=data.amount,
            currency=data.currency,
            paymentMethod=data.paymentMethod,
            paymentGateway=data.paymentGateway,
            merchantTransactionId=data.merchantTransactionId,
            paymentStatus=PaymentStatusEnum.pending,
            refundAmount=Decimal('0'),
            
            # NEW FIELDS
            paymentType=data.paymentType,
            relatedActionId=data.relatedActionId,
            description=data.description,
            depositAmount=data.depositAmount if data.depositAmount else Decimal('0'),
            rentalAmount=data.rentalAmount if data.rentalAmount else Decimal('0')
        )
        
        self.db.add(payment)
        self.db.commit()
        self.db.refresh(payment)
        
        print(f"✅ Payment created: {payment.paymentId} | Type: {payment.paymentType.value} | Amount: ₹{payment.amount}")
        
        return payment
    
    def get_payment_by_id(self, payment_id: int):
        """Get payment by ID"""
        payment = self.db.query(Payment).filter(Payment.id == payment_id).first()
        if not payment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Payment with ID {payment_id} not found"
            )
        return payment
    
    def get_payment_by_payment_id(self, payment_id: str):
        """Get payment by payment ID string"""
        payment = self.db.query(Payment).filter(Payment.paymentId == payment_id).first()
        if not payment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Payment {payment_id} not found"
            )
        return payment
    
    def update_payment(self, payment_id: int, data: PaymentUpdate, is_admin: bool = False):
        """Update payment (typically for status updates)"""
        payment = self.get_payment_by_id(payment_id)
        
        update_data = data.model_dump(exclude_unset=True)
        
        # Set payment date when marking as paid
        if 'paymentStatus' in update_data and update_data['paymentStatus'] == PaymentStatusEnum.paid:
            if not payment.paymentDate:
                update_data['paymentDate'] = datetime.utcnow()
        
        # Set refund date when processing refund
        if 'refundAmount' in update_data and update_data['refundAmount'] > 0:
            if not payment.refundDate:
                update_data['refundDate'] = datetime.utcnow()
                update_data['paymentStatus'] = PaymentStatusEnum.refunded
        
        for field, value in update_data.items():
            setattr(payment, field, value)
        
        self.db.commit()
        self.db.refresh(payment)
        
        # Update booking payment status
        if 'paymentStatus' in update_data:
            booking = payment.booking
            booking.paymentStatus = update_data['paymentStatus']
            self.db.commit()
        
        return payment
    

    def confirm_payment(self, payment_id: str, transaction_id: str):
        """
        Confirm payment after gateway callback
        
        This triggers:
        1. Mark payment as paid
        2. Confirm booking (awards loyalty points)
        3. Send notifications (WebSocket + Email + SMS)
        """
        payment = self.get_payment_by_payment_id(payment_id)
        
        if payment.paymentStatus == PaymentStatusEnum.paid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Payment already confirmed"
            )
        
        payment.paymentStatus = PaymentStatusEnum.paid
        payment.transactionId = transaction_id
        payment.paymentDate = datetime.utcnow()
        
        booking = payment.booking
        booking.paymentStatus = PaymentStatusEnum.paid
        
        self.db.commit()
        self.db.refresh(payment)
        
        try:
            from app.services.booking_service import BookingService
            booking_service = BookingService(self.db)
            booking_service.confirm_booking(booking.bookingId, booking.userId)
            print(f"Booking {booking.bookingId} confirmed")
        except Exception as e:
            print(f"Error confirming booking: {e}")
        
        if settings.NOTIFICATION_WEBSOCKET_ENABLED or settings.NOTIFICATION_EMAIL_ENABLED or settings.NOTIFICATION_SMS_ENABLED:
            try:
                import asyncio
                from app.core.database import mongo_db
                from app.services.notification_service import NotificationService
                
                async def send_notification():
                    notif_service = NotificationService(mongo_db, self.db)
                    await notif_service.notify_payment_success(
                        payment_id=payment.paymentId,
                        booking_id=booking.bookingId,
                        user_id=payment.userId,
                        amount=float(payment.amount)
                    )
                
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(send_notification())
                loop.close()
                
                print(f"Payment success notification sent to user {payment.userId}")
            except Exception as e:
                print(f"Notification error: {e}")
        
        return payment


    def fail_payment(self, payment_id: str, reason: Optional[str] = None):
        """Mark payment as failed and send notification"""
        payment = self.get_payment_by_payment_id(payment_id)
        
        payment.paymentStatus = PaymentStatusEnum.failed
        if reason:
            payment.refundReason = f"Payment failed: {reason}"
        
        booking = payment.booking
        booking.paymentStatus = PaymentStatusEnum.failed
        
        self.db.commit()
        self.db.refresh(payment)
        
        if settings.NOTIFICATION_WEBSOCKET_ENABLED or settings.NOTIFICATION_EMAIL_ENABLED or settings.NOTIFICATION_SMS_ENABLED:
            try:
                import asyncio
                from app.core.database import mongo_db
                from app.services.notification_service import NotificationService
                
                async def send_notification():
                    notif_service = NotificationService(mongo_db, self.db)
                    await notif_service.notify_payment_failed(
                        booking_id=booking.bookingId,
                        user_id=payment.userId,
                        amount=float(payment.amount),
                        reason=reason or "Payment gateway error"
                    )
                
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(send_notification())
                loop.close()
                
                print(f"Payment failed notification sent to user {payment.userId}")
            except Exception as e:
                print(f"Notification error: {e}")
        
        return payment
    
    # ========== REFUND ==========
    
    def process_refund(
        self,
        payment_id: int,
        refund_amount: Decimal,
        refund_reason: str,
        is_admin: bool = False
    ):
        """Process refund - UNIFIED METHOD"""
        if not is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can process refunds"
            )
        
        payment = self.get_payment_by_id(payment_id)
        
        # Allow refund for pending refund payments
        if payment.paymentType in [PaymentTypeEnum.refund, PaymentTypeEnum.deposit_refund]:
            if payment.paymentStatus != PaymentStatusEnum.pending:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Refund already processed"
                )
            
            # Process the refund payment
            payment.paymentStatus = PaymentStatusEnum.refunded
            payment.paymentDate = datetime.utcnow()
            payment.refundDate = datetime.utcnow()
            payment.refundReason = refund_reason
            
            self.db.commit()
            self.db.refresh(payment)
            
            return payment
        
        # Original refund logic for initial/adjustment payments
        if payment.paymentStatus.value != PaymentStatusEnum.paid.value:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Can only refund paid payments"
            )
        
        if refund_amount > payment.amount:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Refund amount (₹{refund_amount}) cannot exceed payment amount (₹{payment.amount})"
            )
        
        if payment.refundAmount > 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Payment already refunded"
            )
        
        payment.refundAmount = refund_amount
        payment.refundDate = datetime.utcnow()
        payment.refundReason = refund_reason
        payment.paymentStatus = PaymentStatusEnum.refunded
        
        # Update booking payment status
        booking = payment.booking
        booking.paymentStatus = PaymentStatusEnum.refunded
        
        # ========== DEDUCT LOYALTY POINTS ON REFUND ==========
        try:
            from app.services.loyalty_service import LoyaltyService
            
            loyalty_service = LoyaltyService(self.db)
            
            # Calculate points to deduct (1 point per ₹100 refunded)
            points_to_deduct = int(float(refund_amount) / 100)
            
            if points_to_deduct > 0:
                try:
                    # Deduct points (as redemption)
                    loyalty_service.redeem_points(
                        user_id=payment.userId,
                        points=points_to_deduct,
                        reason=f"Refund for booking {booking.bookingId} - ₹{refund_amount}",
                        related_id=payment.paymentId
                    )
                    
                    print(f"Deducted {points_to_deduct} points from user {payment.userId} for refund")
                    
                except HTTPException as e:
                    # Insufficient points - just log it
                    print(f"Could not deduct points: {e.detail}")
                    
        except Exception as e:
            print(f"Error deducting loyalty points: {e}")
        # ========== END LOYALTY DEDUCTION ==========
        
        self.db.commit()
        self.db.refresh(payment)
        
        return payment
    
    # ========== LISTING & FILTERING ==========
    
    def list_payments(
        self,
        page: int = 1,
        page_size: int = 10,
        user_id: Optional[int] = None,
        booking_id: Optional[str] = None,
        payment_status: Optional[PaymentStatusEnum] = None,
        payment_gateway: Optional[str] = None,
        is_admin: bool = False,
        current_user_id: Optional[int] = None
    ):
        """List payments with filters and pagination"""
        query = self.db.query(Payment)
        
        # Non-admin users can only see their own payments
        if not is_admin and current_user_id:
            query = query.filter(Payment.userId == current_user_id)
        
        # Apply filters
        if user_id and is_admin:
            query = query.filter(Payment.userId == user_id)
        
        if booking_id:
            query = query.filter(Payment.bookingId == booking_id)
        
        if payment_status:
            query = query.filter(Payment.paymentStatus == payment_status)
        
        if payment_gateway:
            query = query.filter(Payment.paymentGateway == payment_gateway)
        
        # Sort by newest first
        query = query.order_by(Payment.createdAt.desc())
        
        # Pagination
        total = query.count()
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        offset = (page - 1) * page_size
        
        payments = query.offset(offset).limit(page_size).all()
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "payments": payments
        }
    
    def get_booking_payment(self, booking_id: str, user_id: Optional[int] = None, is_admin: bool = False):
        """Get payment for a specific booking"""
        query = self.db.query(Payment).filter(Payment.bookingId == booking_id)
        
        # Non-admin users can only see their own payment
        if not is_admin and user_id:
            query = query.filter(Payment.userId == user_id)
        
        payment = query.first()
        
        if not payment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Payment not found for booking {booking_id}"
            )
        
        return payment
    
    # ========== STATISTICS (ADMIN) ==========
    
    def get_payment_statistics(self):
        """Get payment statistics (admin only)"""
        total_payments = self.db.query(func.count(Payment.id)).scalar()
        
        paid_payments = self.db.query(func.count(Payment.id)).filter(
            Payment.paymentStatus == PaymentStatusEnum.paid
        ).scalar()
        
        total_revenue = self.db.query(func.sum(Payment.amount)).filter(
            Payment.paymentStatus == PaymentStatusEnum.paid
        ).scalar() or Decimal('0')
        
        total_refunds = self.db.query(func.sum(Payment.refundAmount)).filter(
            Payment.paymentStatus == PaymentStatusEnum.refunded
        ).scalar() or Decimal('0')
        
        pending_payments = self.db.query(func.count(Payment.id)).filter(
            Payment.paymentStatus == PaymentStatusEnum.pending
        ).scalar()
        
        failed_payments = self.db.query(func.count(Payment.id)).filter(
            Payment.paymentStatus == PaymentStatusEnum.failed
        ).scalar()
        
        return {
            "total_payments": total_payments,
            "paid_payments": paid_payments,
            "pending_payments": pending_payments,
            "failed_payments": failed_payments,
            "total_revenue": float(total_revenue),
            "total_refunds": float(total_refunds),
            "net_revenue": float(total_revenue - total_refunds)
        }
    
    def get_booking_payments(self, booking_id: str):
        """Get ALL payments for a booking (including adjustments/refunds)"""
        payments = self.db.query(Payment).filter(
            Payment.bookingId == booking_id
        ).order_by(Payment.createdAt.asc()).all()
        
        return payments

    def calculate_booking_balance(self, booking_id: str):
        """Calculate total paid, refunded, and balance due for a booking"""
        payments = self.get_booking_payments(booking_id)
        
        total_paid = Decimal('0')
        total_refunded = Decimal('0')
        
        for payment in payments:
            if payment.paymentStatus == PaymentStatusEnum.paid:
                if payment.paymentType in [PaymentTypeEnum.initial, PaymentTypeEnum.adjustment, PaymentTypeEnum.late_fee]:
                    total_paid += payment.amount
            
            if payment.paymentStatus in [PaymentStatusEnum.refunded, PaymentStatusEnum.partially_refunded]:
                if payment.paymentType in [PaymentTypeEnum.refund, PaymentTypeEnum.deposit_refund]:
                    total_refunded += abs(payment.amount)
        
        booking = self.db.query(Booking).filter(Booking.bookingId == booking_id).first()
        balance_due = booking.totalAmount - total_paid + total_refunded
        
        return {
            "bookingId": booking_id,
            "totalAmount": booking.totalAmount,
            "totalPaid": total_paid,
            "totalRefunded": total_refunded,
            "balanceDue": balance_due,
            "payments": payments
        }
    
    def get_pending_refunds(self):
        """Get all pending refund payments for admin approval"""
        from app.models.users import User
        
        refunds = self.db.query(Payment).join(User).filter(
            Payment.paymentType.in_([PaymentTypeEnum.refund, PaymentTypeEnum.deposit_refund]),
            Payment.paymentStatus == PaymentStatusEnum.pending
        ).order_by(Payment.createdAt.desc()).all()
        
        refund_list = []
        for refund in refunds:
            refund_list.append({
                "paymentId": refund.paymentId,
                "bookingId": refund.bookingId,
                "userId": refund.userId,
                "userName": refund.user.fullName,
                "refundAmount": abs(refund.amount),
                "refundReason": refund.description or refund.refundReason,
                "paymentType": refund.paymentType.value,
                "status": "pending_approval",
                "createdAt": refund.createdAt
            })
        
        return {
            "total": len(refund_list),
            "refunds": refund_list
        }
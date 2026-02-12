import grpc
from concurrent import futures
from sqlalchemy.orm import Session
from app.grpc.generated import payment_pb2, payment_pb2_grpc
from app.services.payment_service import PaymentService
from app.core.database import SessionLocal, mongo_db
from app.schemas.payments import PaymentCreate, PaymentUpdate, PaymentStatusEnum, PaymentTypeEnum
from datetime import datetime
from decimal import Decimal
from typing import Optional
import asyncio


class PaymentGRPCService(payment_pb2_grpc.PaymentServiceServicer):
    """
    Complete gRPC service implementation for Payment operations
    Handles ALL payment-related operations from the REST API router
    """
    
    def _get_db(self):
        """Get database session"""
        db = SessionLocal()
        return db
    
    def _close_db(self, db: Session):
        """Close database session"""
        try:
            db.close()
        except:
            pass
    
    def _payment_to_proto(self, payment) -> payment_pb2.PaymentResponse:
        """Convert SQLAlchemy Payment model to protobuf PaymentResponse"""
        return payment_pb2.PaymentResponse(
            id=payment.id,
            paymentId=payment.paymentId,
            bookingId=payment.bookingId,
            userId=payment.userId,
            amount=float(payment.amount),
            currency=payment.currency,
            paymentMethod=payment.paymentMethod,
            paymentGateway=payment.paymentGateway or "",
            merchantTransactionId=payment.merchantTransactionId or "",
            transactionId=payment.transactionId or "",
            paymentStatus=payment.paymentStatus.value,
            paymentDate=payment.paymentDate.isoformat() if payment.paymentDate else "",
            refundAmount=float(payment.refundAmount),
            refundDate=payment.refundDate.isoformat() if payment.refundDate else "",
            refundReason=payment.refundReason or "",
            
            paymentType=payment.paymentType.value if hasattr(payment, 'paymentType') else "initial",
            relatedActionId=payment.relatedActionId if hasattr(payment, 'relatedActionId') and payment.relatedActionId else 0,
            description=payment.description if hasattr(payment, 'description') and payment.description else "",
            depositAmount=float(payment.depositAmount) if hasattr(payment, 'depositAmount') else 0.0,
            rentalAmount=float(payment.rentalAmount) if hasattr(payment, 'rentalAmount') else 0.0,
            
            createdAt=payment.createdAt.isoformat(),
            updatedAt=payment.updatedAt.isoformat() if payment.updatedAt else ""
        )
    
    def _handle_error(self, context, code, message):
        """Centralized error handling"""
        context.set_code(code)
        context.set_details(message)
        print(f"gRPC Error [{code}]: {message}")
    
    def _send_notification_async(self, notification_func, *args, **kwargs):
        """
        Helper to run async notification functions in sync gRPC context
        """
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(notification_func(*args, **kwargs))
            loop.close()
        except Exception as e:
            print(f"Notification error: {e}")
    
    # ========== PAYMENT CRUD ==========
    
    def CreatePayment(self, request, context):
        """Create new payment record"""
        db = self._get_db()
        try:
            # 🔍 DEBUG: Check what proto sent
            print(f"🔍 gRPC CreatePayment received:")
            print(f"   Payment Type: {request.paymentType if request.HasField('paymentType') else 'NOT SET'}")
            
            payment_data = PaymentCreate(
                bookingId=request.bookingId,
                userId=request.userId,
                amount=Decimal(str(request.amount)),
                currency=request.currency,
                paymentMethod=request.paymentMethod,
                paymentGateway=request.paymentGateway,
                merchantTransactionId=request.merchantTransactionId if request.HasField('merchantTransactionId') else None,
                
                # ✅ ENSURE paymentType is set
                paymentType=PaymentTypeEnum(request.paymentType) if request.HasField('paymentType') and request.paymentType else PaymentTypeEnum.initial,
                relatedActionId=request.relatedActionId if request.HasField('relatedActionId') else None,
                description=request.description if request.HasField('description') else None,
                depositAmount=Decimal(str(request.depositAmount)) if request.HasField('depositAmount') else Decimal('0'),
                rentalAmount=Decimal(str(request.rentalAmount)) if request.HasField('rentalAmount') else Decimal('0')
            )
            
            print(f"🔍 PaymentCreate object:")
            print(f"   Payment Type: {payment_data.paymentType}")
            print(f"   Payment Type Value: {payment_data.paymentType.value}")
            
            payment = PaymentService(db).create_payment(payment_data, request.currentUserId)
            print(f"✅ Payment created: {payment.paymentId}")
            return self._payment_to_proto(payment)
            
        except Exception as e:
            self._handle_error(context, grpc.StatusCode.INTERNAL, str(e))
            return payment_pb2.PaymentResponse()
        finally:
            self._close_db(db)
    
    def GetPayment(self, request, context):
        """
        Get payment by ID
        Route: GET /payments/{payment_id}
        """
        db = self._get_db()
        try:
            payment = PaymentService(db).get_payment_by_id(request.paymentId)
            
            if not request.isAdmin and request.HasField('userId'):
                if payment.userId != request.userId:
                    self._handle_error(
                        context,
                        grpc.StatusCode.PERMISSION_DENIED,
                        "You can only view your own payments"
                    )
                    return payment_pb2.PaymentResponse()
            
            return self._payment_to_proto(payment)
            
        except Exception as e:
            self._handle_error(context, grpc.StatusCode.NOT_FOUND, str(e))
            return payment_pb2.PaymentResponse()
        finally:
            self._close_db(db)
    
    def ListPayments(self, request, context):
        """
        List payments with pagination and filters
        """
        db = self._get_db()
        try:
            result = PaymentService(db).list_payments(
                page=request.page,
                page_size=request.pageSize,
                user_id=request.userId if request.HasField('userId') else None,
                booking_id=request.bookingId if request.HasField('bookingId') else None,
                payment_status=PaymentStatusEnum(request.paymentStatus) if request.HasField('paymentStatus') else None,
                payment_gateway=request.paymentGateway if request.HasField('paymentGateway') else None,
                is_admin=request.isAdmin,
                current_user_id=request.currentUserId if request.HasField('currentUserId') else None
            )
            
            payments_proto = [self._payment_to_proto(p) for p in result['payments']]
            
            print(f"Listed {len(payments_proto)} payments (page {request.page})")
            
            return payment_pb2.PaginatedPaymentsResponse(
                total=result['total'],
                page=result['page'],
                pageSize=result['page_size'],
                totalPages=result['total_pages'],
                payments=payments_proto
            )
            
        except Exception as e:
            self._handle_error(context, grpc.StatusCode.INTERNAL, str(e))
            return payment_pb2.PaginatedPaymentsResponse()
        finally:
            self._close_db(db)
    
    def GetBookingPayment(self, request, context):
        """
        Get payment for a specific booking
        """
        db = self._get_db()
        try:
            user_id = request.userId if request.HasField('userId') else None
            payment = PaymentService(db).get_booking_payment(
                booking_id=request.bookingId,
                user_id=user_id,
                is_admin=request.isAdmin
            )
            
            print(f"Retrieved payment for booking: {request.bookingId}")
            return self._payment_to_proto(payment)
            
        except Exception as e:
            self._handle_error(context, grpc.StatusCode.NOT_FOUND, str(e))
            return payment_pb2.PaymentResponse()
        finally:
            self._close_db(db)
    
    # ========== PAYMENT GATEWAY CALLBACKS (FIXED) ==========
    
    def ConfirmPayment(self, request, context):
        """
        Confirm payment (gateway callback)
        Route: POST /payments/confirm
        
        This triggers:
        1. Update payment status to 'paid'
        2. Confirm booking (awards loyalty points)
        3. Send notifications (WebSocket + Email)
        """
        db = self._get_db()
        try:
            payment_service = PaymentService(db)
            payment = payment_service.confirm_payment(
                request.paymentId,
                request.transactionId
            )
            
            print(f"Payment confirmed: {request.paymentId} | Transaction: {request.transactionId}")
            
            # Send notifications (WebSocket + Email)
            try:
                from app.services.notification_service import NotificationService
                from app.core.config import settings
                
                if settings.NOTIFICATION_WEBSOCKET_ENABLED or settings.NOTIFICATION_EMAIL_ENABLED:
                    async def send_notifications():
                        notif_service = NotificationService(mongo_db, db)
                        await notif_service.notify_payment_success(
                            payment_id=payment.paymentId,
                            booking_id=payment.booking.bookingId,
                            user_id=payment.userId,
                            amount=float(payment.amount)
                        )
                    
                    self._send_notification_async(send_notifications)
                    print(f"Notifications sent for payment {payment.paymentId}")
            
            except Exception as e:
                print(f"Notification error: {e}")
            
            return self._payment_to_proto(payment)
            
        except Exception as e:
            self._handle_error(context, grpc.StatusCode.INTERNAL, str(e))
            return payment_pb2.PaymentResponse()
        finally:
            self._close_db(db)
    
    def FailPayment(self, request, context):
        """
        Mark payment as failed (gateway callback)
        Route: POST /payments/fail
        """
        db = self._get_db()
        try:
            reason = request.reason if request.HasField('reason') else None
            payment_service = PaymentService(db)
            payment = payment_service.fail_payment(request.paymentId, reason)
            
            print(f"Payment failed: {request.paymentId} | Reason: {reason}")
            
            # Send failure notification
            try:
                from app.services.notification_service import NotificationService
                from app.core.config import settings
                
                if settings.NOTIFICATION_WEBSOCKET_ENABLED or settings.NOTIFICATION_EMAIL_ENABLED:
                    async def send_notifications():
                        notif_service = NotificationService(mongo_db, db)
                        await notif_service.notify_payment_failed(
                            booking_id=payment.booking.bookingId,
                            user_id=payment.userId,
                            amount=float(payment.amount),
                            reason=reason or "Payment gateway error"
                        )
                    
                    self._send_notification_async(send_notifications)
                    print(f"Failure notification sent for payment {payment.paymentId}")
            
            except Exception as e:
                print(f"Notification error: {e}")
            
            return self._payment_to_proto(payment)
            
        except Exception as e:
            self._handle_error(context, grpc.StatusCode.INTERNAL, str(e))
            return payment_pb2.PaymentResponse()
        finally:
            self._close_db(db)
    
    # ========== REFUND ==========
    
    def ProcessRefund(self, request, context):
        """
        Process refund for a payment
        """
        db = self._get_db()
        try:
            payment = PaymentService(db).process_refund(
                payment_id=request.paymentId,
                refund_amount=Decimal(str(request.refundAmount)),
                refund_reason=request.refundReason,
                is_admin=True
            )
            
            print(f"Refund processed: Payment ID {request.paymentId} | Amount: ₹{request.refundAmount}")
            return self._payment_to_proto(payment)
            
        except Exception as e:
            self._handle_error(context, grpc.StatusCode.INTERNAL, str(e))
            return payment_pb2.PaymentResponse()
        finally:
            self._close_db(db)
    
    # ========== PAYMENT UPDATE ==========
    
    def UpdatePayment(self, request, context):
        """
        Update payment details (admin only)
        """
        db = self._get_db()
        try:
            update_data = {}
            
            if request.HasField('paymentStatus'):
                update_data['paymentStatus'] = PaymentStatusEnum(request.paymentStatus)
            if request.HasField('transactionId'):
                update_data['transactionId'] = request.transactionId
            if request.HasField('refundAmount'):
                update_data['refundAmount'] = Decimal(str(request.refundAmount))
            if request.HasField('refundReason'):
                update_data['refundReason'] = request.refundReason
            
            payment_update = PaymentUpdate(**update_data)
            payment = PaymentService(db).update_payment(
                request.paymentId,
                payment_update,
                is_admin=True
            )
            
            print(f"Payment updated: ID {request.paymentId}")
            return self._payment_to_proto(payment)
            
        except Exception as e:
            self._handle_error(context, grpc.StatusCode.INTERNAL, str(e))
            return payment_pb2.PaymentResponse()
        finally:
            self._close_db(db)
    
    # ========== STATISTICS ==========
    
    def GetPaymentStatistics(self, request, context):
        """
        Get payment statistics (admin only)
        """
        db = self._get_db()
        try:
            stats = PaymentService(db).get_payment_statistics()
            
            print(f"Payment statistics retrieved")
            print(f"Total Revenue: ₹{stats['total_revenue']}")
            print(f"Net Revenue: ₹{stats['net_revenue']}")
            
            return payment_pb2.PaymentStatisticsResponse(
                totalPayments=stats['total_payments'],
                paidPayments=stats['paid_payments'],
                pendingPayments=stats['pending_payments'],
                failedPayments=stats['failed_payments'],
                totalRevenue=stats['total_revenue'],
                totalRefunds=stats['total_refunds'],
                netRevenue=stats['net_revenue']
            )
            
        except Exception as e:
            self._handle_error(context, grpc.StatusCode.INTERNAL, str(e))
            return payment_pb2.PaymentStatisticsResponse()
        finally:
            self._close_db(db)

    def GetBookingPayments(self, request, context):
        """
        Get ALL payments for a booking (initial + adjustments + refunds)
        Route: GET /payments/booking/{booking_id}/payments
        """
        db = self._get_db()
        try:
            from app.services.payment_service import PaymentService
            
            payment_service = PaymentService(db)
            payments = payment_service.get_booking_payments(request.bookingId)
            
            # Check access control
            if not request.isAdmin and request.HasField('userId'):
                # Verify all payments belong to this user
                for payment in payments:
                    if payment.userId != request.userId:
                        self._handle_error(
                            context,
                            grpc.StatusCode.PERMISSION_DENIED,
                            "You can only view your own payments"
                        )
                        return payment_pb2.GetBookingPaymentsResponse()
            
            # Convert to proto
            payments_proto = [self._payment_to_proto(p) for p in payments]
            
            print(f"Retrieved {len(payments_proto)} payments for booking {request.bookingId}")
            
            return payment_pb2.GetBookingPaymentsResponse(
                payments=payments_proto
            )
            
        except Exception as e:
            self._handle_error(context, grpc.StatusCode.INTERNAL, str(e))
            return payment_pb2.GetBookingPaymentsResponse()
        finally:
            self._close_db(db)

    def GetBookingBalance(self, request, context):
        """
        Get payment balance summary for a booking
        Route: GET /payments/booking/{booking_id}/balance
        """
        db = self._get_db()
        try:
            from app.services.payment_service import PaymentService
            
            payment_service = PaymentService(db)
            balance_data = payment_service.calculate_booking_balance(request.bookingId)
            
            # Check access control
            if not request.isAdmin and request.HasField('userId'):
                # Get booking to check ownership
                from app.models.bookings import Booking
                booking = db.query(Booking).filter(
                    Booking.bookingId == request.bookingId
                ).first()
                
                if booking and booking.userId != request.userId:
                    self._handle_error(
                        context,
                        grpc.StatusCode.PERMISSION_DENIED,
                        "You can only view your own booking balance"
                    )
                    return payment_pb2.BookingBalanceResponse()
            
            # Convert payments to proto
            payments_proto = [self._payment_to_proto(p) for p in balance_data['payments']]
            
            return payment_pb2.BookingBalanceResponse(
                bookingId=balance_data['bookingId'],
                totalAmount=float(balance_data['totalAmount']),
                totalPaid=float(balance_data['totalPaid']),
                totalRefunded=float(balance_data['totalRefunded']),
                balanceDue=float(balance_data['balanceDue']),
                payments=payments_proto
            )
            
        except Exception as e:
            self._handle_error(context, grpc.StatusCode.INTERNAL, str(e))
            return payment_pb2.BookingBalanceResponse()
        finally:
            self._close_db(db)

    def GetPendingRefunds(self, request, context):
        """
        Get all pending refunds for admin approval
        Route: GET /payments/refunds/pending
        """
        db = self._get_db()
        try:
            from app.services.payment_service import PaymentService
            
            payment_service = PaymentService(db)
            refunds_data = payment_service.get_pending_refunds()
            
            # Convert to proto
            refunds_proto = []
            for refund in refunds_data['refunds']:
                refunds_proto.append(payment_pb2.RefundItem(
                    paymentId=refund['paymentId'],
                    bookingId=refund['bookingId'],
                    userId=refund['userId'],
                    userName=refund['userName'],
                    refundAmount=float(refund['refundAmount']),
                    refundReason=refund['refundReason'],
                    paymentType=refund['paymentType'],
                    status=refund['status'],
                    createdAt=refund['createdAt'].isoformat()
                ))
            
            print(f"etrieved {len(refunds_proto)} pending refunds")
            
            return payment_pb2.PendingRefundsResponse(
                total=refunds_data['total'],
                refunds=refunds_proto
            )
            
        except Exception as e:
            self._handle_error(context, grpc.StatusCode.INTERNAL, str(e))
            return payment_pb2.PendingRefundsResponse()
        finally:
            self._close_db(db)
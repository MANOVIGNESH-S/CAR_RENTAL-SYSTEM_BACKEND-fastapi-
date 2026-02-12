from typing import Type
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field
from datetime import datetime
from app.services.booking_service import BookingService
from app.services.payment_service import PaymentService
from app.schemas.payments import PaymentCreate
from app.models.payments import PaymentTypeEnum
from app.core.database import SessionLocal


class CreatePaymentInput(BaseModel):
    booking_id: str
    payment_method: str 
    user_id: int


class CreatePaymentTool(BaseTool):
    name: str = "create_payment"  
    description: str = "Create and auto-confirm a payment"
    args_schema: Type[BaseModel] = CreatePaymentInput

    def _run(self, booking_id: str, payment_method: str, user_id: int):
        db = SessionLocal()
        try:
            booking = BookingService(db).get_booking_by_id(booking_id)

            if booking.userId != user_id:
                return "Error: Booking does not belong to this user."

            amount = booking.totalAmount
            deposit = booking.securityDeposit
            rental = deposit + amount

            payment_data = PaymentCreate(
                bookingId=booking_id,
                userId=user_id,
                amount=amount,
                currency="INR",
                paymentMethod=payment_method,
                paymentGateway="mock_gateway",
                merchantTransactionId=f"TXN-{int(datetime.now().timestamp())}",
                paymentType=PaymentTypeEnum.initial,
                relatedActionId=0,
                description=f"Payment for {booking_id}",
                depositAmount=deposit,
                rentalAmount=rental
            )

            service = PaymentService(db)
            payment = service.create_payment(payment_data, current_user_id=user_id)

            txn_id = f"GW-{int(datetime.now().timestamp())}"
            service.confirm_payment(payment.paymentId, txn_id)

            return (
                f"PAYMENT SUCCESS!\n"
                f"Payment ID: {payment.paymentId}\n"
                f"Transaction ID: {txn_id}\n"
                f"Booking: {booking_id}\n"
                f"Amount: ₹{amount}\n"
                f"Status: Paid"
            )

        except Exception as e:
            return f"Payment failed: {str(e)}"
        finally:
            db.close()
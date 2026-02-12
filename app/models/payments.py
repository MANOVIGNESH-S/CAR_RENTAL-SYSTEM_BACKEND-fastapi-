from sqlalchemy import Column, Integer, String, Text, DECIMAL, Enum, TIMESTAMP, ForeignKey, Index, CheckConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base


class PaymentStatusEnum(enum.Enum):
    pending = "pending"
    paid = "paid"
    failed = "failed"
    refunded = "refunded"
    partially_refunded = "partially_refunded"

class PaymentTypeEnum(enum.Enum):
    initial = "initial"                # First booking payment
    adjustment = "adjustment"          # Extensions, car changes (user pays more)
    refund = "refund"                  # Cancellations, car downgrades (user gets money back)
    deposit_refund = "deposit_refund"  # Security deposit return
    late_fee = "late_fee"              # Overdue charges
    damage_charge = "damage_charge"    # Vehicle damage costs

class Payment(Base):
    __tablename__ = "payments"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    paymentId = Column(String(50), unique=True, nullable=False, index=True)
    bookingId = Column(String(50), ForeignKey("bookings.bookingId", ondelete="RESTRICT"), nullable=False, index=True)
    userId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    amount = Column(DECIMAL(10, 2), nullable=False)
    currency = Column(String(10), default="INR", nullable=False)
    paymentMethod = Column(String(30), nullable=False)
    paymentStatus = Column(Enum(PaymentStatusEnum), default=PaymentStatusEnum.pending, nullable=False, index=True)
    transactionId = Column(String(100), nullable=True, index=True)
    merchantTransactionId = Column(String(100), nullable=True)
    paymentGateway = Column(String(50), nullable=False)
    paymentDate = Column(TIMESTAMP(timezone=True), nullable=True)
    refundAmount = Column(DECIMAL(10, 2), default=0, nullable=False)
    refundDate = Column(TIMESTAMP(timezone=True), nullable=True)
    refundReason = Column(Text, nullable=True)
    createdAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    paymentType = Column(
        Enum(PaymentTypeEnum), 
        default=PaymentTypeEnum.initial, 
        nullable=False, 
        index=True
    )
    relatedActionId = Column(Integer, nullable=True, index=True)
    description = Column(Text, nullable=True)
    depositAmount = Column(DECIMAL(10, 2), default=0, nullable=False)
    rentalAmount = Column(DECIMAL(10, 2), default=0, nullable=False)
    
    __table_args__ = (
        Index('idx_payments_user_status', 'userId', 'paymentStatus'),
        Index('idx_payments_booking_status', 'bookingId', 'paymentStatus'),
        Index('idx_payments_gateway_transaction', 'paymentGateway', 'transactionId'),
        CheckConstraint('amount > 0', name='check_payment_amount_positive'),
        CheckConstraint('"refundAmount" >= 0', name='check_refund_amount'),
        CheckConstraint('"refundAmount" <= amount', name='check_refund_not_exceed_amount'),
    )
    
    booking = relationship("Booking", back_populates="payments")
    user = relationship("User", back_populates="payments")
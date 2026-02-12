from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum
from decimal import Decimal

class PaymentTypeEnum(str, Enum):
    initial = "initial"
    adjustment = "adjustment"
    refund = "refund"
    deposit_refund = "deposit_refund"
    late_fee = "late_fee"
    damage_charge = "damage_charge"

class PaymentMethodEnum(str, Enum):
    credit_card = "credit_card"
    debit_card = "debit_card"
    upi = "upi"
    netbanking = "netbanking"
    wallet = "wallet"


class PaymentStatusEnum(str, Enum):
    pending = "pending"
    paid = "paid"
    failed = "failed"
    refunded = "refunded"
    partially_refunded = "partially_refunded"


class PaymentBase(BaseModel):
    amount: Decimal = Field(max_digits=10, decimal_places=2)
    currency: str = Field(default="INR", max_length=10)
    paymentMethod: str = Field(max_length=30)
    paymentGateway: str = Field(max_length=50)


class PaymentCreate(PaymentBase):
    bookingId: str
    userId: int
    merchantTransactionId: Optional[str] = Field(None, max_length=100)
    paymentType: PaymentTypeEnum
    relatedActionId: Optional[int] = None
    description: Optional[str] = None
    depositAmount: Decimal = Field(default=Decimal('0'), max_digits=10, decimal_places=2)
    rentalAmount: Decimal = Field(default=Decimal('0'), max_digits=10, decimal_places=2)


class PaymentUpdate(BaseModel):
    paymentStatus: Optional[PaymentStatusEnum] = None
    transactionId: Optional[str] = Field(None, max_length=100)
    refundAmount: Optional[Decimal] = Field(None, max_digits=10, decimal_places=2)
    refundReason: Optional[str] = None


class PaymentResponse(PaymentBase):
    id: int
    paymentId: str
    bookingId: str
    userId: int
    paymentStatus: PaymentStatusEnum
    transactionId: Optional[str]
    merchantTransactionId: Optional[str]
    paymentDate: Optional[datetime]
    refundAmount: Decimal
    refundDate: Optional[datetime]
    refundReason: Optional[str]
    paymentType: PaymentTypeEnum
    relatedActionId: Optional[int]
    description: Optional[str]
    depositAmount: Decimal
    rentalAmount: Decimal
    createdAt: datetime
    updatedAt: Optional[datetime] = None

    class Config:
        from_attributes = True

class BookingBalanceResponse(BaseModel):
    bookingId: str
    totalAmount: Decimal
    totalPaid: Decimal
    totalRefunded: Decimal
    balanceDue: Decimal
    payments: List[PaymentResponse]

class RefundListItem(BaseModel):
    paymentId: str
    bookingId: str
    userId: int
    userName: str
    refundAmount: Decimal
    refundReason: str
    paymentType: PaymentTypeEnum
    status: str
    createdAt: datetime

class PendingRefundsResponse(BaseModel):
    total: int
    refunds: List[RefundListItem]
    
class PaymentConfirmRequest(BaseModel):
    paymentId: str
    transactionId: str


class PaymentFailRequest(BaseModel):
    paymentId: str
    reason: Optional[str] = None


class RefundRequest(BaseModel):
    refundAmount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    refundReason: str


class PaginatedPaymentsResponse(BaseModel):
    total: int
    page: int
    page_size: int
    total_pages: int
    payments: List[PaymentResponse]


class PaymentStatisticsResponse(BaseModel):
    total_payments: int
    paid_payments: int
    pending_payments: int
    failed_payments: int
    total_revenue: float
    total_refunds: float
    net_revenue: float
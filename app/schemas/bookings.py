from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import date, time, datetime
from enum import Enum
from decimal import Decimal


class BookingStatusEnum(str, Enum):
    pending = "pending"
    confirmed = "confirmed"
    in_progress = "in_progress"
    completed = "completed"
    cancelled = "cancelled"


class PaymentStatusEnum(str, Enum):
    pending = "pending"
    paid = "paid"
    refunded = "refunded"
    failed = "failed"

class BookingActionEnum(str, Enum):
    create = "create"
    update = "update"
    extend = "extend"
    reschedule = "reschedule"
    cancel = "cancel"
    complete = "complete"

class BookingBase(BaseModel):
    startDate: date
    endDate: date
    startTime: time
    endTime: time
    pickupLocation: str = Field(max_length=200)
    returnLocation: str = Field(max_length=200)
    isHourlyRate: bool
    specialInstructions: Optional[str] = None


class BookingCreate(BookingBase):
    userId: int
    vehicleId: int
    hours: int = 0
    days: int = 0
    baseAmount: Decimal = Field(max_digits=10, decimal_places=2)
    additionalServicesAmount: Decimal = Field(default=0, max_digits=10, decimal_places=2)
    taxAmount: Decimal = Field(max_digits=10, decimal_places=2)
    totalAmount: Decimal = Field(max_digits=10, decimal_places=2)
    securityDeposit: Decimal = Field(max_digits=10, decimal_places=2)
    currency: str = Field(default="INR", max_length=10)
    assignedLicense: Optional[str] = Field(None, max_length=30)

    @field_validator('endDate')
    def validate_dates(cls, v, info):
        if 'startDate' in info.data and v < info.data['startDate']:
            raise ValueError('End date must be after start date')
        return v


class BookingUpdate(BaseModel):
    startDate: Optional[date] = None
    endDate: Optional[date] = None
    startTime: Optional[time] = None
    endTime: Optional[time] = None
    pickupLocation: Optional[str] = None
    returnLocation: Optional[str] = None
    status: Optional[BookingStatusEnum] = None
    paymentStatus: Optional[PaymentStatusEnum] = None
    specialInstructions: Optional[str] = None


class BookingResponse(BookingBase):
    id: int
    bookingId: str
    userId: int
    vehicleId: int
    bookedDates: List[str]
    hours: int
    days: int
    baseAmount: Decimal
    additionalServicesAmount: Decimal
    taxAmount: Decimal
    totalAmount: Decimal
    securityDeposit: Decimal
    currency: str
    status: BookingStatusEnum
    paymentStatus: PaymentStatusEnum
    assignedLicense: Optional[str]
    bookingDate: datetime
    lastModified: Optional[datetime] = None

    class Config:
        from_attributes = True

class BookingHistoryBase(BaseModel):
    action: BookingActionEnum
    details: str


class BookingHistoryCreate(BookingHistoryBase):
    bookingId: str
    performedBy: int


class BookingHistoryResponse(BookingHistoryBase):
    id: int
    bookingId: str
    performedBy: int
    timestamp: datetime

    class Config:
        from_attributes = True


class BookingHistoryItemResponse(BaseModel):
    """Single history record"""
    id: int
    bookingId: str
    action: str
    details: str
    performedBy: Optional[int]
    performedByName: str
    performedByType: str
    timestamp: datetime
    
    class Config:
        from_attributes = True


class BookingHistoryListResponse(BaseModel):
    """Complete booking history"""
    bookingId: str
    totalRecords: int
    history: List[BookingHistoryItemResponse]

class PaymentDetailsResponse(BaseModel):
    """Payment details for booking modifications"""
    paymentId: str
    amount: float
    currency: str
    description: str
    status: str


class BookingExtensionBase(BaseModel):
    previousEndDate: date
    previousEndTime: Optional[time] = None
    newEndDate: date
    newEndTime: Optional[time] = None
    additionalDays: int = 0
    additionalHours: int = 0
    additionalCost: Decimal = Field(max_digits=10, decimal_places=2)


class BookingExtensionCreate(BaseModel):
    """
    SIMPLIFIED: User only provides booking ID and new end date/time
    System calculates additionalCost automatically
    """
    bookingId: str
    newEndDate: date
    newEndTime: Optional[time] = None  # Required for hourly bookings


class BookingExtensionResponse(BookingExtensionBase):
    """
    UPDATED: Now includes payment details
    """
    id: int
    bookingId: str
    extendedAt: datetime
    
    paymentRequired: bool
    paymentDetails: Optional[PaymentDetailsResponse] = None

    class Config:
        from_attributes = True

class BookingRescheduleBase(BaseModel):
    previousStartDate: date
    previousEndDate: date
    previousStartTime: Optional[time] = None
    previousEndTime: Optional[time] = None
    newStartDate: date
    newEndDate: date
    newStartTime: Optional[time] = None
    newEndTime: Optional[time] = None
    priceDifference: Decimal = Field(max_digits=10, decimal_places=2)


class BookingRescheduleCreate(BaseModel):
    """
    SIMPLIFIED: User only provides new dates/times
    System calculates priceDifference automatically
    """
    bookingId: str
    newStartDate: date
    newEndDate: date
    newStartTime: Optional[time] = None  # Required for hourly bookings
    newEndTime: Optional[time] = None    # Required for hourly bookings


class BookingRescheduleResponse(BookingRescheduleBase):
    """
    UPDATED: Now includes payment/refund details
    """
    id: int
    bookingId: str
    rescheduledAt: datetime
    
    paymentDetails: Optional[Dict[str, Any]] = None
    # Structure:
    # {
    #   "action": "payment_required" | "refund_pending" | "no_payment_required",
    #   "paymentId": "PAY...",
    #   "amount": 1500.00,
    #   "message": "Please pay ₹1500 to confirm reschedule"
    # }

    class Config:
        from_attributes = True

class BookingCarChangeBase(BaseModel):
    previousCarId: int
    newCarId: int
    priceDifference: Decimal = Field(max_digits=10, decimal_places=2)
    reason: str = Field(max_length=200)


class BookingCarChangeCreate(BaseModel):
    """
    SIMPLIFIED: User only provides new car and reason
    System calculates priceDifference automatically
    """
    bookingId: str
    previousCarId: int
    newCarId: int
    reason: str = Field(max_length=200)


class BookingCarChangeResponse(BookingCarChangeBase):
    """
    UPDATED: Now includes payment/refund details
    """
    id: int
    bookingId: str
    changedAt: datetime
    paymentDetails: Optional[Dict[str, Any]] = None
    # Structure same as reschedule

    class Config:
        from_attributes = True

class BookingCancellationCreate(BaseModel):
    """
    SIMPLIFIED: User only provides reason
    System calculates cancellationFee and refundAmount automatically
    """
    bookingId: str
    cancellationReason: str = Field(max_length=100)
    cancellationComments: Optional[str] = None


class BookingCancellationResponse(BaseModel):
    """
    UPDATED: Now includes refund payment details
    """
    id: int
    bookingId: str
    cancellationReason: str
    cancellationComments: Optional[str]
    cancellationFee: Decimal
    refundAmount: Decimal
    cancelledAt: datetime
    
    refundPaymentId: Optional[str] = None
    refundStatus: str  # "pending_admin_approval" | "no_refund"
    policyApplied: Optional[str] = None  # e.g., "3-7 days before start (25% fee)"

    class Config:
        from_attributes = True

class PaginatedBookingsResponse(BaseModel):
    total: int
    page: int
    page_size: int
    total_pages: int
    bookings: List[BookingResponse]
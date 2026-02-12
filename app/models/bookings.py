from sqlalchemy import Column, Integer, String, Date, Time, Boolean, JSON, Text, DECIMAL, Enum, TIMESTAMP, ForeignKey, Index, CheckConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base


class BookingStatusEnum(enum.Enum):
    pending = "pending"
    confirmed = "confirmed"
    cancelled = "cancelled"
    completed = "completed"
    in_progress = "in_progress"


class PaymentStatusEnum(enum.Enum):
    pending = "pending"
    paid = "paid"
    refunded = "refunded"


class BookingActionEnum(enum.Enum):
    create = "create"
    update = "update"
    extend = "extend"
    reschedule = "reschedule"
    cancel = "cancel"
    complete = "complete"


class Booking(Base):
    __tablename__ = "bookings"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    bookingId = Column(String(50), unique=True, nullable=False, index=True)
    userId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    vehicleId = Column(Integer, ForeignKey("vehicles.id", ondelete="RESTRICT"), nullable=False, index=True)
    startDate = Column(Date, nullable=False)
    endDate = Column(Date, nullable=False)
    startTime = Column(Time, nullable=False)
    endTime = Column(Time, nullable=False)
    bookedDates = Column(JSON, nullable=False)
    pickupLocation = Column(String(200), nullable=False)
    returnLocation = Column(String(200), nullable=False)
    isHourlyRate = Column(Boolean, nullable=False)
    hours = Column(Integer, default=0, nullable=False)
    days = Column(Integer, default=0, nullable=False)
    baseAmount = Column(DECIMAL(10, 2), nullable=False)
    additionalServicesAmount = Column(DECIMAL(10, 2), default=0, nullable=False)
    taxAmount = Column(DECIMAL(10, 2), nullable=False)
    totalAmount = Column(DECIMAL(10, 2), nullable=False)
    securityDeposit = Column(DECIMAL(10, 2), nullable=False)
    currency = Column(String(10), default="INR", nullable=False)
    status = Column(Enum(BookingStatusEnum), default=BookingStatusEnum.pending, nullable=False, index=True)
    paymentStatus = Column(Enum(PaymentStatusEnum), default=PaymentStatusEnum.pending, nullable=False)
    specialInstructions = Column(Text, nullable=True)
    assignedLicense = Column(String(30), nullable=True)
    bookingDate = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    lastModified = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    
    __table_args__ = (
        Index('idx_bookings_user_status', 'userId', 'status'),
        Index('idx_bookings_vehicle_dates', 'vehicleId', 'startDate', 'endDate'),
        Index('idx_bookings_status_payment', 'status', 'paymentStatus'),
        CheckConstraint('"endDate" >= "startDate"', name='check_booking_dates'),
        CheckConstraint('"totalAmount" >= 0', name='check_booking_total_amount'),
        CheckConstraint('"baseAmount" >= 0', name='check_booking_base_amount'),
    )
    
    user = relationship("User", back_populates="bookings")
    vehicle = relationship("Vehicle", back_populates="bookings")
    payments = relationship("Payment", back_populates="booking", cascade="all, delete-orphan")
    history = relationship("BookingHistory", back_populates="booking", cascade="all, delete-orphan")
    extensions = relationship("BookingExtension", back_populates="booking", cascade="all, delete-orphan")
    reschedules = relationship("BookingReschedule", back_populates="booking", cascade="all, delete-orphan")
    car_changes = relationship("BookingCarChange", back_populates="booking", cascade="all, delete-orphan")
    cancellation = relationship("BookingCancellation", back_populates="booking", uselist=False, cascade="all, delete-orphan")
    offer_usage = relationship("UserOfferUsage", back_populates="booking", cascade="all, delete-orphan")


class BookingHistory(Base):
    __tablename__ = "booking_history"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    bookingId = Column(String(50), ForeignKey("bookings.bookingId", ondelete="CASCADE"), nullable=False, index=True)
    action = Column(Enum(BookingActionEnum), nullable=False)
    details = Column(Text, nullable=False)
    performedBy = Column(Integer, ForeignKey("users.id"), nullable=False)
    timestamp = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False, index=True)
    
    __table_args__ = (
        Index('idx_booking_history_booking_timestamp', 'bookingId', 'timestamp'),
    )
    
    booking = relationship("Booking", back_populates="history")
    user = relationship("User")


class BookingExtension(Base):
    """
    Booking Extension Model
    
    UPDATED: Now supports both daily and hourly booking extensions
    """
    __tablename__ = "booking_extensions"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    bookingId = Column(String(50), ForeignKey("bookings.bookingId", ondelete="CASCADE"), nullable=False, index=True)
    
    # Date fields (required for all extensions)
    previousEndDate = Column(Date, nullable=False)
    newEndDate = Column(Date, nullable=False)
    
    previousEndTime = Column(Time, nullable=True)
    newEndTime = Column(Time, nullable=True)
    
    # Extension amounts
    additionalDays = Column(Integer, default=0, nullable=False)
    additionalHours = Column(Integer, default=0, nullable=False)  
    additionalCost = Column(DECIMAL(10, 2), nullable=False)
    
    # Timestamp
    extendedAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    
    __table_args__ = (
        CheckConstraint('"newEndDate" >= "previousEndDate"', name='check_extension_dates'),
        CheckConstraint('"additionalDays" >= 0', name='check_extension_days'),
        CheckConstraint('"additionalHours" >= 0', name='check_extension_hours'), 
        CheckConstraint('"additionalCost" >= 0', name='check_extension_cost'),
    )
    
    booking = relationship("Booking", back_populates="extensions")


class BookingReschedule(Base):
    """
    Booking Reschedule Model
    
    UPDATED: Now supports both daily and hourly booking reschedules
    """
    __tablename__ = "booking_reschedules"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    bookingId = Column(String(50), ForeignKey("bookings.bookingId", ondelete="CASCADE"), nullable=False, index=True)
    
    # Previous dates (required)
    previousStartDate = Column(Date, nullable=False)
    previousEndDate = Column(Date, nullable=False)
    
    previousStartTime = Column(Time, nullable=True)
    previousEndTime = Column(Time, nullable=True)
    
    # New dates (required)
    newStartDate = Column(Date, nullable=False)
    newEndDate = Column(Date, nullable=False)
    
    newStartTime = Column(Time, nullable=True)
    newEndTime = Column(Time, nullable=True)
    
    # Price adjustment
    priceDifference = Column(DECIMAL(10, 2), nullable=False)
    
    # Timestamp
    rescheduledAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    
    __table_args__ = (
        CheckConstraint('"newEndDate" >= "newStartDate"', name='check_reschedule_dates'),
        CheckConstraint('"previousEndDate" >= "previousStartDate"', name='check_previous_dates'),
    )
    
    booking = relationship("Booking", back_populates="reschedules")


class BookingCarChange(Base):
    """
    Booking Car Change Model
    
    Tracks when a booking's vehicle is changed
    """
    __tablename__ = "booking_car_changes"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    bookingId = Column(String(50), ForeignKey("bookings.bookingId", ondelete="CASCADE"), nullable=False, index=True)
    previousCarId = Column(Integer, ForeignKey("vehicles.id"), nullable=False)
    newCarId = Column(Integer, ForeignKey("vehicles.id"), nullable=False)
    priceDifference = Column(DECIMAL(10, 2), nullable=False)
    reason = Column(String(200), nullable=False)
    changedAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    
    __table_args__ = (
        CheckConstraint('"previousCarId" != "newCarId"', name='check_car_change_different'),
    )
    
    booking = relationship("Booking", back_populates="car_changes")
    previous_vehicle = relationship("Vehicle", foreign_keys=[previousCarId], back_populates="booking_car_changes_previous")
    new_vehicle = relationship("Vehicle", foreign_keys=[newCarId], back_populates="booking_car_changes_new")


class BookingCancellation(Base):
    """
    Booking Cancellation Model
    
    Tracks booking cancellations with refund calculations
    """
    __tablename__ = "booking_cancellations"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    bookingId = Column(String(50), ForeignKey("bookings.bookingId", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    cancellationReason = Column(String(100), nullable=False)
    cancellationComments = Column(Text, nullable=True)
    cancellationFee = Column(DECIMAL(10, 2), default=0, nullable=False)
    refundAmount = Column(DECIMAL(10, 2), default=0, nullable=False)
    cancelledAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    
    __table_args__ = (
        CheckConstraint('"cancellationFee" >= 0', name='check_cancellation_fee'),
        CheckConstraint('"refundAmount" >= 0', name='check_refund_amount'),
    )
    
    booking = relationship("Booking", back_populates="cancellation")
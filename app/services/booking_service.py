from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from fastapi import HTTPException, status
from app.core.config import settings
from app.models.bookings import (
    Booking, BookingHistory, BookingExtension, BookingReschedule,
    BookingCarChange, BookingCancellation
)
from app.models.vehicles import Vehicle
from app.models.users import User
from app.models.documents import UserDocuments, AdditionalLicense
from app.schemas.bookings import (
    BookingCreate, BookingUpdate,
    BookingHistoryCreate, BookingExtensionCreate,
    BookingRescheduleCreate, BookingCarChangeCreate,
    BookingCancellationCreate, BookingStatusEnum,
    PaymentStatusEnum, BookingActionEnum
)
from app.models.payments import Payment

from app.schemas.payments import PaymentCreate, PaymentTypeEnum
from datetime import datetime, date, time, timedelta
from decimal import Decimal
from typing import Optional
import uuid
import math


class BookingService:
    def __init__(self, db: Session):
        self.db = db
    
    # ========== HELPER METHODS ==========
    
    def _generate_booking_id(self) -> str:
        """Generate unique booking ID"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        random_part = str(uuid.uuid4().hex)[:6].upper()
        return f"BK{timestamp}{random_part}"
    
    def _get_booked_dates(self, start_date: date, end_date: date) -> list:
        """Generate list of booked dates"""
        dates = []
        current = start_date
        while current <= end_date:
            dates.append(current.strftime("%Y-%m-%d"))
            current += timedelta(days=1)
        return dates
    
    def _create_history(self, booking_id: str, action: BookingActionEnum, details: str, user_id: int):
        """Create booking history entry"""
        history = BookingHistory(
            bookingId=booking_id,
            action=action,
            details=details,
            performedBy=user_id
        )
        self.db.add(history)
    
    def _check_hourly_conflict(
        self, 
        vehicle_id: int, 
        booking_date: date, 
        start_time: time, 
        end_time: time,
        exclude_booking_id: Optional[str] = None
    ) -> bool:
        """Check if there's a conflict for hourly booking"""
        # Check for daily bookings that block the entire day
        daily_conflict = self.db.query(Booking).filter(
            Booking.vehicleId == vehicle_id,
            Booking.status.in_([BookingStatusEnum.confirmed, BookingStatusEnum.pending]),
            Booking.isHourlyRate == False,
            Booking.startDate <= booking_date,
            Booking.endDate >= booking_date
        )
        
        if exclude_booking_id:
            daily_conflict = daily_conflict.filter(Booking.bookingId != exclude_booking_id)
        
        if daily_conflict.first():
            return True
        
        # Check for overlapping hourly bookings
        hourly_conflict = self.db.query(Booking).filter(
            Booking.vehicleId == vehicle_id,
            Booking.status.in_([BookingStatusEnum.confirmed, BookingStatusEnum.pending]),
            Booking.isHourlyRate == True,
            Booking.startDate == booking_date,
            or_(
                and_(Booking.startTime <= start_time, Booking.endTime > start_time),
                and_(Booking.startTime < end_time, Booking.endTime >= end_time),
                and_(Booking.startTime >= start_time, Booking.endTime <= end_time)
            )
        )
        
        if exclude_booking_id:
            hourly_conflict = hourly_conflict.filter(Booking.bookingId != exclude_booking_id)
        
        return hourly_conflict.first() is not None
    
    def _check_daily_conflict(
        self,
        vehicle_id: int,
        start_date: date,
        end_date: date,
        exclude_booking_id: Optional[str] = None
    ) -> Optional[Booking]:
        """Check if there's a conflict for daily booking"""
        # Check for daily booking conflicts
        daily_conflict = self.db.query(Booking).filter(
            Booking.vehicleId == vehicle_id,
            Booking.status.in_([BookingStatusEnum.confirmed, BookingStatusEnum.pending]),
            Booking.isHourlyRate == False,
            or_(
                and_(Booking.startDate <= start_date, Booking.endDate >= start_date),
                and_(Booking.startDate <= end_date, Booking.endDate >= end_date),
                and_(Booking.startDate >= start_date, Booking.endDate <= end_date)
            )
        )
        
        if exclude_booking_id:
            daily_conflict = daily_conflict.filter(Booking.bookingId != exclude_booking_id)
        
        conflict = daily_conflict.first()
        if conflict:
            return conflict
        
        # Check for hourly bookings on any requested date
        current_date = start_date
        while current_date <= end_date:
            hourly_conflict = self.db.query(Booking).filter(
                Booking.vehicleId == vehicle_id,
                Booking.status.in_([BookingStatusEnum.confirmed, BookingStatusEnum.pending]),
                Booking.isHourlyRate == True,
                Booking.startDate == current_date
            )
            
            if exclude_booking_id:
                hourly_conflict = hourly_conflict.filter(Booking.bookingId != exclude_booking_id)
            
            conflict = hourly_conflict.first()
            if conflict:
                return conflict
            
            current_date += timedelta(days=1)
        
        return None
    
    def _check_user_overlap(
        self,
        user_id: int,
        start_date: date,
        end_date: date,
        is_hourly: bool,
        start_time: Optional[time] = None,
        end_time: Optional[time] = None,
        assigned_license: Optional[str] = None,
        exclude_booking_id: Optional[str] = None
    ) -> Optional[Booking]:
        """
        Check if user has overlapping bookings
        
        Prevents same user from booking multiple cars for same time period
        UNLESS they use a different additional license (different driver)
        """
        # Get user's own license number
        user_docs = self.db.query(UserDocuments).filter(
            UserDocuments.userId == user_id
        ).first()
        
        user_own_license = user_docs.licenseNumber if user_docs else None
        
        if is_hourly:
            # Check hourly overlaps
            query = self.db.query(Booking).filter(
                Booking.userId == user_id,
                Booking.status.in_([BookingStatusEnum.confirmed, BookingStatusEnum.pending]),
                Booking.isHourlyRate == True,
                Booking.startDate == start_date,
                or_(
                    and_(Booking.startTime <= start_time, Booking.endTime > start_time),
                    and_(Booking.startTime < end_time, Booking.endTime >= end_time),
                    and_(Booking.startTime >= start_time, Booking.endTime <= end_time)
                )
            )
        else:
            # Check daily overlaps
            query = self.db.query(Booking).filter(
                Booking.userId == user_id,
                Booking.status.in_([BookingStatusEnum.confirmed, BookingStatusEnum.pending]),
                or_(
                    and_(Booking.startDate <= start_date, Booking.endDate >= start_date),
                    and_(Booking.startDate <= end_date, Booking.endDate >= end_date),
                    and_(Booking.startDate >= start_date, Booking.endDate <= end_date)
                )
            )
        
        if exclude_booking_id:
            query = query.filter(Booking.bookingId != exclude_booking_id)
        
        overlapping_booking = query.first()
        
        if not overlapping_booking:
            return None  # No overlap, all good
        
        # There's an overlap - check if using different driver
        if assigned_license and overlapping_booking.assignedLicense:
            # Both bookings have assigned licenses
            if assigned_license != overlapping_booking.assignedLicense:
                # Different drivers - allow it
                return None
        elif assigned_license and not overlapping_booking.assignedLicense:
            # New booking uses additional license, old one uses own license
            if assigned_license != user_own_license:
                return None
        elif not assigned_license and overlapping_booking.assignedLicense:
            # New booking uses own license, old one uses additional license
            if user_own_license != overlapping_booking.assignedLicense:
                return None
        
        # Same driver or can't determine - block it
        return overlapping_booking
    
    def _validate_additional_license(self, user_id: int, license_number: str):
        """Validate that the assigned license belongs to user and is verified"""
        # Check if it's user's own license
        user_docs = self.db.query(UserDocuments).filter(
            UserDocuments.userId == user_id
        ).first()
        
        if user_docs and user_docs.licenseNumber == license_number:
            # Using own license - check if verified
            if not user_docs.licenseVerified:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Your primary license is not verified yet. Please wait for admin verification."
                )
            return True
        
        # Check if it's an additional license
        additional = self.db.query(AdditionalLicense).filter(
            AdditionalLicense.userId == user_id,
            AdditionalLicense.licenseNumber == license_number
        ).first()
        
        if not additional:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"License {license_number} not found in your account. Please add it first."
            )
        
        if not additional.isVerified:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Additional license for {additional.holderName} is not verified yet."
            )
        
        # Check expiry
        if additional.licenseExpiry < date.today():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"License for {additional.holderName} has expired on {additional.licenseExpiry}"
            )
        
        return True
    
    # ========== BOOKING CRUD ==========
    
    def create_booking(self, data: BookingCreate, current_user_id: int, offer_code: Optional[str] = None):
        """
        Create new booking with comprehensive validation
        
        Validates:
        1. Vehicle availability
        2. Hourly/Daily booking rules
        3. User overlap prevention
        4. Additional license verification
        """
        # Verify vehicle exists and is available
        vehicle = self.db.query(Vehicle).filter(Vehicle.id == data.vehicleId).first()
        if not vehicle:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Vehicle with ID {data.vehicleId} not found"
            )
        
        if not vehicle.availability or vehicle.maintenance:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Vehicle '{vehicle.name}' is not available for booking"
            )
        
        # ========== VALIDATE BOOKING TYPE ==========
        if data.isHourlyRate:
            # HOURLY BOOKING VALIDATIONS
            if data.startDate != data.endDate:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Hourly bookings must be within a single day (startDate = endDate)"
                )
            
            if not data.startTime or not data.endTime:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Hourly bookings require startTime and endTime"
                )
            
            if data.endTime <= data.startTime:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="End time must be after start time"
                )
            
            # Calculate duration
            start_datetime = datetime.combine(data.startDate, data.startTime)
            end_datetime = datetime.combine(data.endDate, data.endTime)
            duration_hours = (end_datetime - start_datetime).total_seconds() / 3600
            
            if duration_hours < 2:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Hourly bookings must be at least 2 hours"
                )
            
            if duration_hours > 12:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Bookings over 12 hours must use daily rate"
                )
            
            # Check vehicle conflicts
            has_conflict = self._check_hourly_conflict(
                vehicle_id=data.vehicleId,
                booking_date=data.startDate,
                start_time=data.startTime,
                end_time=data.endTime
            )
            
            if has_conflict:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Vehicle is already booked during {data.startTime} - {data.endTime} on {data.startDate}"
                )
        else:
            # DAILY BOOKING VALIDATIONS
            conflicting = self._check_daily_conflict(
                vehicle_id=data.vehicleId,
                start_date=data.startDate,
                end_date=data.endDate
            )
            
            if conflicting:
                if conflicting.isHourlyRate:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=f"Vehicle has an hourly booking on {conflicting.startDate} from {conflicting.startTime} to {conflicting.endTime}"
                    )
                else:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=f"Vehicle is already booked from {conflicting.startDate} to {conflicting.endDate}"
                    )
        
        # ========== CHECK USER OVERLAP (PREVENT DOUBLE BOOKING) ==========
        user_overlap = self._check_user_overlap(
            user_id=current_user_id,
            start_date=data.startDate,
            end_date=data.endDate,
            is_hourly=data.isHourlyRate,
            start_time=data.startTime,
            end_time=data.endTime,
            assigned_license=data.assignedLicense
        )
        
        if user_overlap:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"You already have a booking from {user_overlap.startDate} to {user_overlap.endDate}. "
                       f"To book multiple vehicles for the same time, use a different additional license (family/friend)."
            )
        
        # ========== VALIDATE ADDITIONAL LICENSE IF PROVIDED ==========
        if data.assignedLicense:
            self._validate_additional_license(current_user_id, data.assignedLicense)
        
        # ========== GENERATE BOOKING ==========
        booking_id = self._generate_booking_id()
        booked_dates = self._get_booked_dates(data.startDate, data.endDate)
        
        # ========== APPLY OFFER IF PROVIDED ==========
        final_amount = data.totalAmount
        discount_applied = Decimal('0')
        offer_applied = None
        
        if offer_code:
            try:
                from app.services.offer_service import OfferService
                offer_service = OfferService(self.db)
                
                offer = offer_service.validate_offer(offer_code, current_user_id, data.totalAmount)
                discount = offer_service.calculate_discount(offer, data.totalAmount)
                
                final_amount = data.totalAmount - discount
                discount_applied = discount
                offer_applied = offer.code
                
                print(f"Offer '{offer_code}' applied: ₹{discount} discount")
                
            except HTTPException as e:
                print(f"Offer validation failed: {e.detail}")
        
        # ========== CREATE BOOKING ==========
        booking = Booking(
            bookingId=booking_id,
            userId=data.userId,
            vehicleId=data.vehicleId,
            startDate=data.startDate,
            endDate=data.endDate,
            startTime=data.startTime,
            endTime=data.endTime,
            bookedDates=booked_dates,
            hours=data.hours,
            days=data.days,
            pickupLocation=data.pickupLocation,
            returnLocation=data.returnLocation,
            isHourlyRate=data.isHourlyRate,
            baseAmount=data.baseAmount,
            additionalServicesAmount=data.additionalServicesAmount,
            taxAmount=data.taxAmount,
            totalAmount=final_amount,
            securityDeposit=data.securityDeposit,
            currency=data.currency,
            status=BookingStatusEnum.pending,
            paymentStatus=PaymentStatusEnum.pending,
            assignedLicense=data.assignedLicense,
            specialInstructions=data.specialInstructions
        )
        
        self.db.add(booking)
        self.db.flush()
        
        # Create history
        if data.isHourlyRate:
            history_detail = f"Hourly booking created for {vehicle.name} on {data.startDate} from {data.startTime} to {data.endTime} ({data.hours} hours)"
        else:
            history_detail = f"Daily booking created for {vehicle.name} from {data.startDate} to {data.endDate} ({data.days} days)"
        
        if data.assignedLicense:
            history_detail += f" | Driver License: {data.assignedLicense}"
        
        if offer_applied and discount_applied > 0:
            history_detail += f" | Offer: {offer_applied} (₹{discount_applied} discount)"
        
        self._create_history(booking_id, BookingActionEnum.create, history_detail, current_user_id)
        
        # ========== APPLY OFFER USAGE ==========
        if offer_applied and discount_applied > 0:
            try:
                from app.services.offer_service import OfferService
                offer_service = OfferService(self.db)
                offer_service.apply_offer(offer_applied, current_user_id, booking_id, data.totalAmount)
                print(f"Offer usage recorded for booking {booking_id}")
            except Exception as e:
                print(f"Error recording offer usage: {e}")
        
        self.db.commit()
        self.db.refresh(booking)
        
        return booking
    
 
    
    def get_booking_by_id(self, booking_id: int):
        """Get booking by ID"""
        booking = self.db.query(Booking).filter(Booking.bookingId == booking_id).first()
        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Booking with ID {booking_id} not found"
            )
        return booking
    
    def get_booking_by_booking_id(self, booking_id: str):
        """Get booking by booking ID string"""
        booking = self.db.query(Booking).filter(Booking.bookingId == booking_id).first()
        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Booking {booking_id} not found"
            )
        return booking
    
    def update_booking(self, booking_id: int, data: BookingUpdate, user_id: int, is_admin: bool = False):
        """Update booking"""
        booking = self.get_booking_by_id(booking_id)
        
        # Check ownership
        if not is_admin and booking.userId != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only update your own bookings"
            )
        
        # Check if booking can be updated
        if booking.status in [BookingStatusEnum.completed, BookingStatusEnum.cancelled]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot update {booking.status.value} booking"
            )
        
        update_data = data.model_dump(exclude_unset=True)
        
        # Update booked dates if dates changed
        if 'startDate' in update_data or 'endDate' in update_data:
            new_start = update_data.get('startDate', booking.startDate)
            new_end = update_data.get('endDate', booking.endDate)
            update_data['bookedDates'] = self._get_booked_dates(new_start, new_end)
        
        for field, value in update_data.items():
            setattr(booking, field, value)
        
        # Create history entry
        self._create_history(
            booking.bookingId,
            BookingActionEnum.update,
            f"Booking updated",
            user_id
        )
        
        self.db.commit()
        self.db.refresh(booking)
        
        return booking
    
    def delete_booking(self, booking_id: int, user_id: int, is_admin: bool = False):
        """Delete booking (soft delete by cancelling)"""
        booking = self.get_booking_by_id(booking_id)
        
        if not is_admin and booking.userId != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only delete your own bookings"
            )
        
        if booking.status == BookingStatusEnum.completed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete completed booking"
            )
        
        booking.status = BookingStatusEnum.cancelled
        
        self._create_history(
            booking.bookingId,
            BookingActionEnum.cancel,
            "Booking deleted/cancelled",
            user_id
        )
        
        self.db.commit()
        
        return {"message": f"Booking {booking.bookingId} cancelled successfully"}
    
    def confirm_booking(self, booking_id: str, user_id: int):
        """
        Confirm booking, award loyalty points, and send notifications
        
        Called after successful payment.
        """
        booking = self.get_booking_by_booking_id(booking_id)
        
        booking.status = BookingStatusEnum.confirmed
        booking.paymentStatus = PaymentStatusEnum.paid
        
        self._create_history(
            booking_id,
            BookingActionEnum.update,
            "Booking confirmed after successful payment",
            user_id
        )
        
        try:
            from app.services.loyalty_service import LoyaltyService
            from app.schemas.loyalty import LoyaltyAccountCreate
            
            loyalty_service = LoyaltyService(self.db)
            
            base_points = int(float(booking.totalAmount) / 100)
            
            if base_points > 0:
                try:
                    loyalty_account = loyalty_service.get_loyalty_account(user_id)
                    membership_level = loyalty_account.membershipLevel.value
                    
                    bonus_multiplier = {
                        "bronze": 0,
                        "silver": 0.02,
                        "gold": 0.05,
                        "platinum": 0.10
                    }
                    
                    bonus = bonus_multiplier.get(membership_level, 0)
                    bonus_points = int(base_points * bonus)
                    total_points = base_points + bonus_points
                    
                    loyalty_service.add_points(
                        user_id=user_id,
                        points=total_points,
                        reason=f"Booking #{booking.bookingId} - ₹{booking.totalAmount} ({membership_level.upper()} +{int(bonus*100)}%)",
                        related_id=booking.bookingId
                    )
                    
                    print(f"Awarded {total_points} points to user {user_id}")
                    
                except HTTPException as e:
                    if "not found" in str(e.detail).lower():
                        loyalty_account = loyalty_service.create_loyalty_account(
                            LoyaltyAccountCreate(userId=user_id, referralCode="")
                        )
                        
                        loyalty_service.add_points(
                            user_id=user_id,
                            points=base_points,
                            reason=f"Booking #{booking.bookingId} - ₹{booking.totalAmount}",
                            related_id=booking.bookingId
                        )
                        
                        print(f"Created loyalty account and awarded {base_points} points")
                    else:
                        raise
                
                try:
                    referral = loyalty_service.complete_referral_booking(
                        referee_user_id=user_id,
                        booking_id=booking.bookingId,
                        booking_amount=float(booking.totalAmount)
                    )
                    
                    if referral:
                        print(f"Referral completed! 100 points to referrer")
                except Exception as e:
                    print(f"Error completing referral: {e}")
        
        except Exception as e:
            print(f"Error awarding loyalty points: {e}")
        
        self.db.commit()
        self.db.refresh(booking)
        
        if settings.NOTIFICATION_WEBSOCKET_ENABLED or settings.NOTIFICATION_EMAIL_ENABLED or settings.NOTIFICATION_SMS_ENABLED:
            try:
                import asyncio
                from app.core.database import mongo_db
                from app.services.notification_service import NotificationService
                
                async def send_notification():
                    notif_service = NotificationService(mongo_db, self.db)
                    await notif_service.notify_booking_confirmed(
                        booking_id=booking.bookingId,
                        user_id=user_id,
                        vehicle_name=booking.vehicle.name,
                        start_date=booking.startDate.strftime("%Y-%m-%d"),
                        total_amount=float(booking.totalAmount)
                    )
                
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(send_notification())
                loop.close()
                
                print(f"Booking confirmation notification sent to user {user_id}")
            except Exception as e:
                print(f"Notification error: {e}")
        
        return booking
    
    def mark_pickup(self, booking_id: str, admin_id: int):
        """Mark booking as picked up (confirmed → in_progress)"""
        booking = self.get_booking_by_booking_id(booking_id)
        
        # Check status
        if booking.status.value != "confirmed":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot mark pickup. Status: {booking.status.value} (must be 'confirmed')"
            )
        
        # Check payment
        if booking.paymentStatus.value != "paid":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot mark pickup. Payment: {booking.paymentStatus.value} (must be 'paid')"
            )
        
        # Update status
        from app.schemas.bookings import BookingStatusEnum
        booking.status = BookingStatusEnum.in_progress
        
        self._create_history(
            booking_id,
            BookingActionEnum.update,
            f"Pickup completed. License: {booking.assignedLicense or 'Primary'}",
            admin_id  # ← Changed from None to admin_id
        )
        
        self.db.commit()
        self.db.refresh(booking)
        return booking


    def mark_return(self, booking_id: str, admin_id: int):
        """Mark booking as returned (in_progress → completed)"""
        booking = self.get_booking_by_booking_id(booking_id)
        
        # Check status (allow both in_progress and confirmed)
        if booking.status.value not in ["in_progress", "confirmed"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot mark return. Status: {booking.status.value}"
            )
        
        # Update status
        from app.schemas.bookings import BookingStatusEnum
        booking.status = BookingStatusEnum.completed
        
        self._create_history(
            booking_id,
            BookingActionEnum.complete,
            "Return completed. Booking finished.",
            admin_id  # ← Changed from None to admin_id
        )
        
        self.db.commit()
        self.db.refresh(booking)
        return booking
    
    # ========== OVERDUE DETECTION (NEW) ==========
    
    def get_overdue_bookings(self):
        """Get all bookings that are overdue"""
        from app.schemas.bookings import BookingStatusEnum as StatusEnum
        
        now = datetime.utcnow()
        today = now.date()
        current_time = now.time()
        
        overdue = self.db.query(Booking).filter(
            Booking.status == StatusEnum.in_progress,
            or_(
                # Daily bookings past end date
                and_(
                    Booking.isHourlyRate == False,
                    Booking.endDate < today
                ),
                # Hourly bookings past end time on same day
                and_(
                    Booking.isHourlyRate == True,
                    Booking.endDate == today,
                    Booking.endTime < current_time
                ),
                # Hourly bookings past end date
                and_(
                    Booking.isHourlyRate == True,
                    Booking.endDate < today
                )
            )
        ).all()
        
        return overdue
    
    def calculate_late_fee(self, booking: Booking) -> Decimal:
        """
        Calculate late fee for overdue booking
        
        Logic:
        - Hourly: vehicle.pricePerHour hours late
        - Daily: vehicle.pricePerDay days late
        """
        from datetime import datetime, timezone
        
        # Get current time (timezone-aware)
        now = datetime.now(timezone.utc)
        
        # Get vehicle details
        vehicle = booking.vehicle
        
        if not vehicle:
            # Fallback to default rates if vehicle not found
            if booking.isHourlyRate:
                return Decimal(0)
            else:
                return Decimal(0)
        
        if booking.isHourlyRate:
            
            # Combine date + time for accurate calculation
            end_datetime = datetime.combine(booking.endDate, booking.endTime)
            
            # Make timezone-aware if needed
            if end_datetime.tzinfo is None:
                end_datetime = end_datetime.replace(tzinfo=timezone.utc)
            
            # Calculate hours overdue
            overdue_seconds = (now - end_datetime).total_seconds()
            overdue_hours = max(0, overdue_seconds / 3600)  # Keep as float for partial hours
            
            # Use vehicle's hourly rate
            late_fee = Decimal(str(overdue_hours)) * vehicle.pricePerHour
            
            return late_fee.quantize(Decimal('0.01'))
        
        else:
            # Calculate days overdue
            overdue_days = max(0, (now.date() - booking.endDate).days)
            
            # Use vehicle's daily rate
            late_fee = Decimal(overdue_days) * vehicle.pricePerDay
    
            return late_fee.quantize(Decimal('0.01'))
    
    # ========== LISTING & FILTERING ==========
    
    def list_bookings(
        self,
        page: int = 1,
        page_size: int = 10,
        status: Optional[BookingStatusEnum] = None,
        payment_status: Optional[PaymentStatusEnum] = None,
        user_id: Optional[int] = None,
        vehicle_id: Optional[int] = None,
        is_admin: bool = False,
        current_user_id: Optional[int] = None
    ):
        """List bookings with pagination and filters"""
        query = self.db.query(Booking)
        
        # Non-admin users can only see their own bookings
        if not is_admin and current_user_id:
            query = query.filter(Booking.userId == current_user_id)
        
        # Apply filters
        if status:
            query = query.filter(Booking.status == status)
        
        if payment_status:
            query = query.filter(Booking.paymentStatus == payment_status)
        
        if user_id and is_admin:
            query = query.filter(Booking.userId == user_id)
        
        if vehicle_id:
            query = query.filter(Booking.vehicleId == vehicle_id)
        
        # Sort by newest first
        query = query.order_by(Booking.bookingDate.desc())
        
        # Pagination
        total = query.count()
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        offset = (page - 1) * page_size
        
        bookings = query.offset(offset).limit(page_size).all()
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "bookings": bookings
        }
    
    
    def extend_booking(self, data: BookingExtensionCreate, user_id: int):
        """
        Extend booking
        """
        booking = self.get_booking_by_booking_id(data.bookingId)
        
        allowed_statuses = ["confirmed", "pending", "in_progress"]
        
        if booking.status.value not in allowed_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot extend booking with status: {booking.status.value}"
            )
        
        # Get vehicle for rate calculation
        vehicle = booking.vehicle
        
        # ========== CALCULATE ADDITIONAL COST ==========
        if booking.isHourlyRate:
            if not data.newEndTime:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="newEndTime is required for hourly bookings"
                )
            
            current_end = datetime.combine(booking.endDate, booking.endTime)
            new_end = datetime.combine(data.newEndDate, data.newEndTime)
            
            if new_end <= current_end:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="New end date/time must be after current end date/time"
                )
            
            additional_hours = int((new_end - current_end).total_seconds() / 3600)
            additional_cost = Decimal(additional_hours) * vehicle.pricePerHour
            
        else:
            if data.newEndDate <= booking.endDate:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="New end date must be after current end date"
                )
            
            additional_days = (data.newEndDate - booking.endDate).days
            additional_cost = Decimal(additional_days) * vehicle.pricePerDay
            additional_hours = 0
        
        # Override with user-provided cost if exists (for admin adjustments)
        if hasattr(data, 'additionalCost') and data.additionalCost:
            additional_cost = data.additionalCost
        
        # ========== CHECK VEHICLE AVAILABILITY ==========
        self._check_vehicle_availability_for_extension(
            booking.vehicleId,
            booking.bookingId,
            booking.endDate,
            data.newEndDate,
            booking.endTime if booking.isHourlyRate else None,
            data.newEndTime if booking.isHourlyRate else None
        )
        
        # ========== CREATE EXTENSION RECORD ==========
        extension = BookingExtension(
            bookingId=data.bookingId,
            previousEndDate=booking.endDate,
            previousEndTime=booking.endTime if booking.isHourlyRate else None,
            newEndDate=data.newEndDate,
            newEndTime=data.newEndTime if booking.isHourlyRate else None,
            additionalDays=additional_days if not booking.isHourlyRate else 0,
            additionalHours=additional_hours if booking.isHourlyRate else 0,
            additionalCost=additional_cost
        )
        
        self.db.add(extension)
        self.db.flush()  # Get extension.id
        
        # ========== CREATE ADJUSTMENT PAYMENT ==========
        from app.services.payment_service import PaymentService
        from app.schemas.payments import PaymentCreate, PaymentTypeEnum
        
        payment_service = PaymentService(self.db)
        
        adjustment_payment = payment_service.create_payment(
            PaymentCreate(
                bookingId=booking.bookingId,
                userId=booking.userId,
                amount=additional_cost,
                currency=booking.currency,
                paymentMethod="pending",  # User will select method
                paymentGateway="pending",
                paymentType=PaymentTypeEnum.adjustment,
                relatedActionId=extension.id,
                description=f"Booking extension: {additional_hours if booking.isHourlyRate else additional_days} {'hours' if booking.isHourlyRate else 'days'}",
                depositAmount=Decimal('0'),
                rentalAmount=additional_cost
            ),
            current_user_id=user_id
        )
        
        # ========== UPDATE BOOKING ==========
        if booking.isHourlyRate:
            booking.endDate = data.newEndDate
            booking.endTime = data.newEndTime
            booking.hours += additional_hours
        else:
            booking.endDate = data.newEndDate
            booking.days += additional_days
        
        booking.totalAmount += additional_cost
        booking.bookedDates = self._get_booked_dates(booking.startDate, data.newEndDate)
        
        # Create history
        details = f"Booking extended by {additional_hours if booking.isHourlyRate else additional_days} {'hours' if booking.isHourlyRate else 'days'} (until {data.newEndDate}). Additional cost: ₹{additional_cost}"
        
        self._create_history(
            data.bookingId,
            BookingActionEnum.extend,
            details,
            user_id
        )
        
        self.db.commit()
        self.db.refresh(extension)
        
        # ========== RETURN WITH PAYMENT DETAILS ==========
        from app.schemas.bookings import PaymentDetailsResponse

        return {
            # Flatten extension fields
            "id": extension.id,
            "bookingId": extension.bookingId,
            "previousEndDate": extension.previousEndDate,
            "previousEndTime": extension.previousEndTime,
            "newEndDate": extension.newEndDate,
            "newEndTime": extension.newEndTime,
            "additionalDays": extension.additionalDays,
            "additionalHours": extension.additionalHours,
            "additionalCost": extension.additionalCost,
            "extendedAt": extension.extendedAt,
            
            # Add payment fields
            "paymentRequired": True,
            "paymentDetails": PaymentDetailsResponse(
                paymentId=adjustment_payment.paymentId,
                amount=float(additional_cost),
                currency=booking.currency,
                description=f"Extension payment for booking {booking.bookingId}",
                status="pending"
            )
        }

    
    def reschedule_booking(self, data: BookingRescheduleCreate, user_id: int):
        """
        Reschedule booking dates/times with payment handling
        
        Creates adjustment or refund payment based on price difference
        """
        booking = self.get_booking_by_booking_id(data.bookingId)
        
        if booking.status in [BookingStatusEnum.completed, BookingStatusEnum.cancelled]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot reschedule {booking.status.value} booking"
            )
        
        # Get vehicle for rate calculation
        vehicle = booking.vehicle
        
        # ========== CALCULATE PRICE DIFFERENCE ==========
        if booking.isHourlyRate:
            if not data.newStartTime or not data.newEndTime:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="newStartTime and newEndTime are required for hourly bookings"
                )
            
            new_start = datetime.combine(data.newStartDate, data.newStartTime)
            new_end = datetime.combine(data.newEndDate, data.newEndTime)
            
            if new_end <= new_start:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="End date/time must be after start date/time"
                )
            
            new_hours = int((new_end - new_start).total_seconds() / 3600)
            new_cost = Decimal(new_hours) * vehicle.pricePerHour
            price_difference = new_cost - (Decimal(booking.hours) * vehicle.pricePerHour)
            
            booking.startDate = data.newStartDate
            booking.endDate = data.newEndDate
            booking.startTime = data.newStartTime
            booking.endTime = data.newEndTime
            booking.hours = new_hours
            
        else:
            if data.newEndDate <= data.newStartDate:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="End date must be after start date"
                )
            
            new_days = (data.newEndDate - data.newStartDate).days
            new_cost = Decimal(new_days) * vehicle.pricePerDay
            price_difference = new_cost - (Decimal(booking.days) * vehicle.pricePerDay)
            
            booking.startDate = data.newStartDate
            booking.endDate = data.newEndDate
            booking.days = new_days
        
        # ========== CHECK VEHICLE AVAILABILITY ==========
        self._check_vehicle_availability_for_reschedule(
            booking.vehicleId,
            booking.bookingId,
            data.newStartDate,
            data.newEndDate,
            data.newStartTime if booking.isHourlyRate else None,
            data.newEndTime if booking.isHourlyRate else None
        )
        
        # ========== CREATE RESCHEDULE RECORD ==========
        reschedule = BookingReschedule(
            bookingId=data.bookingId,
            previousStartDate=booking.startDate,  # Use current values before update
            previousEndDate=booking.endDate,
            previousStartTime=booking.startTime if booking.isHourlyRate else None,
            previousEndTime=booking.endTime if booking.isHourlyRate else None,
            newStartDate=data.newStartDate,
            newEndDate=data.newEndDate,
            newStartTime=data.newStartTime if booking.isHourlyRate else None,
            newEndTime=data.newEndTime if booking.isHourlyRate else None,
            priceDifference=price_difference
        )
        
        self.db.add(reschedule)
        self.db.flush()
        
        # ========== CREATE PAYMENT (ADJUSTMENT OR REFUND) ==========
        from app.services.payment_service import PaymentService
        from app.schemas.payments import PaymentCreate, PaymentTypeEnum
        
        payment_service = PaymentService(self.db)
        payment_details = None
        
        if price_difference > 0:
            # User pays more (adjustment payment)
            adjustment_payment = payment_service.create_payment(
                PaymentCreate(
                    bookingId=booking.bookingId,
                    userId=booking.userId,
                    amount=price_difference,
                    currency=booking.currency,
                    paymentMethod="pending",
                    paymentGateway="pending",
                    paymentType=PaymentTypeEnum.adjustment,
                    relatedActionId=reschedule.id,
                    description=f"Booking reschedule price adjustment: +₹{price_difference}",
                    depositAmount=Decimal('0'),
                    rentalAmount=price_difference
                ),
                current_user_id=user_id
            )
            
            payment_details = {
                "action": "payment_required",
                "paymentId": adjustment_payment.paymentId,
                "amount": float(price_difference),
                "message": f"Please pay ₹{price_difference} to confirm reschedule"
            }
        
        elif price_difference < 0:
            # User gets refund
            refund_payment = payment_service.create_payment(
                PaymentCreate(
                    bookingId=booking.bookingId,
                    userId=booking.userId,
                    amount=abs(price_difference),  # Store as positive
                    currency=booking.currency,
                    paymentMethod="refund",
                    paymentGateway="system",
                    paymentType=PaymentTypeEnum.refund,
                    relatedActionId=reschedule.id,
                    description=f"Booking reschedule refund: ₹{abs(price_difference)}",
                    depositAmount=Decimal('0'),
                    rentalAmount=abs(price_difference)
                ),
                current_user_id=user_id
            )
            
            payment_details = {
                "action": "refund_pending",
                "paymentId": refund_payment.paymentId,
                "refundAmount": float(abs(price_difference)),
                "message": f"₹{abs(price_difference)} will be refunded after admin approval"
            }
        
        else:
            payment_details = {
                "action": "no_payment_required",
                "message": "No price change"
            }
        
        # ========== UPDATE BOOKING ==========
        booking.totalAmount += price_difference
        booking.bookedDates = self._get_booked_dates(data.newStartDate, data.newEndDate)
        
        # Create history
        details = f"Booking rescheduled to {data.newStartDate} - {data.newEndDate}. Price difference: ₹{price_difference}"
        
        self._create_history(
            data.bookingId,
            BookingActionEnum.reschedule,
            details,
            user_id
        )
        
        self.db.commit()
        self.db.refresh(reschedule)
        
        return {
            "id": reschedule.id,
            "bookingId": reschedule.bookingId,
            "previousStartDate": reschedule.previousStartDate,
            "previousEndDate": reschedule.previousEndDate,
            "previousStartTime": reschedule.previousStartTime,
            "previousEndTime": reschedule.previousEndTime,
            "newStartDate": reschedule.newStartDate,
            "newEndDate": reschedule.newEndDate,
            "newStartTime": reschedule.newStartTime,
            "newEndTime": reschedule.newEndTime,
            "priceDifference": reschedule.priceDifference,
            "rescheduledAt": reschedule.rescheduledAt,
            "paymentDetails": payment_details
        }

    def _check_vehicle_availability_for_extension(
        self,
        vehicle_id: int,
        current_booking_id: str,
        current_end_date: date,
        new_end_date: date,
        current_end_time: Optional[time] = None,
        new_end_time: Optional[time] = None
    ):
        """
        Check if vehicle is available for extended period
        
        Only checks the EXTENSION period (current_end to new_end)
        """
        query = self.db.query(Booking).filter(
            Booking.vehicleId == vehicle_id,
            Booking.bookingId != current_booking_id,
            Booking.status.in_([
                BookingStatusEnum.pending,
                BookingStatusEnum.confirmed,
                BookingStatusEnum.in_progress
            ])
        )
        
        if current_end_time and new_end_time:
            # Hourly booking: Check time overlap
            current_end_dt = datetime.combine(current_end_date, current_end_time)
            new_end_dt = datetime.combine(new_end_date, new_end_time)
            
            # Find conflicts in extension period
            conflicts = query.filter(
                or_(
                    # Existing booking starts during extension period
                    and_(
                        Booking.startDate >= current_end_date,
                        Booking.startDate <= new_end_date
                    ),
                    # Existing booking ends during extension period
                    and_(
                        Booking.endDate >= current_end_date,
                        Booking.endDate <= new_end_date
                    ),
                    # Existing booking overlaps extension period
                    and_(
                        Booking.startDate <= current_end_date,
                        Booking.endDate >= new_end_date
                    )
                )
            ).all()
            
        else:
            # Daily booking: Check date overlap
            conflicts = query.filter(
                and_(
                    Booking.startDate <= new_end_date,
                    Booking.endDate >= current_end_date
                )
            ).all()
        
        if conflicts:
            conflict = conflicts[0]
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Vehicle is already booked from {conflict.startDate} to {conflict.endDate}"
            )


    def _check_vehicle_availability_for_reschedule(
        self,
        vehicle_id: int,
        current_booking_id: str,
        new_start_date: date,
        new_end_date: date,
        new_start_time: Optional[time] = None,
        new_end_time: Optional[time] = None
    ):
        """
        Check if vehicle is available for rescheduled period
        """
        query = self.db.query(Booking).filter(
            Booking.vehicleId == vehicle_id,
            Booking.bookingId != current_booking_id,
            Booking.status.in_([
                BookingStatusEnum.pending,
                BookingStatusEnum.confirmed,
                BookingStatusEnum.in_progress
            ])
        )
        
        if new_start_time and new_end_time:
            # Hourly booking: Check time overlap
            conflicts = query.filter(
                and_(
                    Booking.startDate <= new_end_date,
                    Booking.endDate >= new_start_date
                )
            ).all()
            
            # TODO: Add more precise time-based conflict check
            
        else:
            # Daily booking: Check date overlap
            conflicts = query.filter(
                and_(
                    Booking.startDate <= new_end_date,
                    Booking.endDate >= new_start_date
                )
            ).all()
        
        if conflicts:
            conflict = conflicts[0]
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Vehicle is already booked from {conflict.startDate} to {conflict.endDate}"
            )
    
    
    def change_car(self, data: BookingCarChangeCreate, user_id: int, is_admin: bool = False):
        """
        Change vehicle for booking with payment handling
    
        UPDATED: Creates adjustment or refund payment based on price difference
        """
        booking = self.get_booking_by_booking_id(data.bookingId)
        
        if booking.status in [BookingStatusEnum.completed, BookingStatusEnum.cancelled]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot change vehicle for {booking.status.value} booking"
            )
        
        # Get old and new vehicles
        old_vehicle = booking.vehicle
        new_vehicle = self.db.query(Vehicle).filter(Vehicle.id == data.newCarId).first()
        
        if not new_vehicle:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Vehicle with ID {data.newCarId} not found"
            )
        
        if not new_vehicle.availability or new_vehicle.maintenance:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Vehicle '{new_vehicle.name}' is not available"
            )

        if booking.isHourlyRate:
            old_cost = Decimal(booking.hours) * old_vehicle.pricePerHour
            new_cost = Decimal(booking.hours) * new_vehicle.pricePerHour
        else:
            old_cost = Decimal(booking.days) * old_vehicle.pricePerDay
            new_cost = Decimal(booking.days) * new_vehicle.pricePerDay
        
        price_difference = new_cost - old_cost
        
    
        query = self.db.query(Booking).filter(
            Booking.vehicleId == data.newCarId,
            Booking.status.in_([
                BookingStatusEnum.pending,
                BookingStatusEnum.confirmed,
                BookingStatusEnum.in_progress
            ]),
            Booking.bookingId != data.bookingId
        )
        
        if booking.isHourlyRate:
            # Hourly booking: Check both date AND time overlap
            conflicting = query.filter(
                and_(
                    Booking.startDate <= booking.endDate,
                    Booking.endDate >= booking.startDate
                )
            ).all()
            
            # Further filter by time overlap
            for conflict in conflicting:
                booking_start = datetime.combine(booking.startDate, booking.startTime)
                booking_end = datetime.combine(booking.endDate, booking.endTime)
                conflict_start = datetime.combine(conflict.startDate, conflict.startTime)
                conflict_end = datetime.combine(conflict.endDate, conflict.endTime)
                
                # Check time overlap
                if not (booking_end <= conflict_start or booking_start >= conflict_end):
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=f"New vehicle is already booked from {conflict.startDate} {conflict.startTime} to {conflict.endDate} {conflict.endTime}"
                    )
        
        else:
            # Daily booking: Check date overlap only
            conflicting = query.filter(
                and_(
                    Booking.startDate <= booking.endDate,
                    Booking.endDate >= booking.startDate
                )
            ).first()
            
            if conflicting:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"New vehicle is already booked from {conflicting.startDate} to {conflicting.endDate}"
                )
    
        car_change = BookingCarChange(
            bookingId=data.bookingId,
            previousCarId=data.previousCarId,
            newCarId=data.newCarId,
            priceDifference=price_difference,
            reason=data.reason
        )
        
        self.db.add(car_change)
        self.db.flush()
        
     
        from app.services.payment_service import PaymentService
        from app.schemas.payments import PaymentCreate, PaymentTypeEnum
        
        payment_service = PaymentService(self.db)
        payment_details = None
        
        if price_difference > 0:
            # User pays more (adjustment payment)
            adjustment_payment = payment_service.create_payment(
                PaymentCreate(
                    bookingId=booking.bookingId,
                    userId=booking.userId,
                    amount=price_difference,
                    currency=booking.currency,
                    paymentMethod="pending",
                    paymentGateway="pending",
                    paymentType=PaymentTypeEnum.adjustment,
                    relatedActionId=car_change.id,
                    description=f"Car change: {old_vehicle.name} → {new_vehicle.name} (+₹{price_difference})",
                    depositAmount=Decimal('0'),
                    rentalAmount=price_difference
                ),
                current_user_id=user_id
            )
            
            payment_details = {
                "action": "payment_required",
                "paymentId": adjustment_payment.paymentId,
                "amount": float(price_difference),
                "message": f"Please pay ₹{price_difference} to confirm car change"
            }
            
            print(f"Adjustment payment created: {adjustment_payment.paymentId}")
        
        elif price_difference < 0:
            # User gets refund
            refund_payment = payment_service.create_payment(
                PaymentCreate(
                    bookingId=booking.bookingId,
                    userId=booking.userId,
                    amount=abs(price_difference),
                    currency=booking.currency,
                    paymentMethod="refund",
                    paymentGateway="system",
                    paymentType=PaymentTypeEnum.refund,
                    relatedActionId=car_change.id,
                    description=f"Car change refund: {old_vehicle.name} → {new_vehicle.name} (₹{abs(price_difference)})",
                    depositAmount=Decimal('0'),
                    rentalAmount=abs(price_difference)
                ),
                current_user_id=user_id
            )
            
            payment_details = {
                "action": "refund_pending",
                "paymentId": refund_payment.paymentId,
                "refundAmount": float(abs(price_difference)),
                "message": f"₹{abs(price_difference)} will be refunded after admin approval"
            }
            
            print(f"Refund payment created: {refund_payment.paymentId}")
        
        else:
            # No price difference
            payment_details = {
                "action": "no_payment_required",
                "message": "No price change (same rate vehicles)"
            }
            
            print("ℹNo price difference - same vehicle rate")
        
      
        booking.vehicleId = data.newCarId
        booking.totalAmount += price_difference
        
        action_user = "Admin" if is_admin else "User"
        self._create_history(
            data.bookingId,
            BookingActionEnum.update,
            f"{action_user} changed vehicle from {old_vehicle.name} to {new_vehicle.name}. Price difference: ₹{price_difference}. Reason: {data.reason}",
            user_id
        )
        
        self.db.commit()
        self.db.refresh(car_change)
        
        print(f"Car change completed for booking {data.bookingId}")
        
   
        return {
            "id": car_change.id,
            "bookingId": car_change.bookingId,
            "previousCarId": car_change.previousCarId,
            "newCarId": car_change.newCarId,
            "priceDifference": car_change.priceDifference,
            "reason": car_change.reason,
            "changedAt": car_change.changedAt,
            "paymentDetails": payment_details
        }
        
    def cancel_booking(self, data: BookingCancellationCreate, user_id: int):
        """
        Cancel booking with automatic fee calculation and refund payment
        
        FIXED: Handles extended bookings correctly
        """
        from datetime import datetime, timezone
        
        booking = self.get_booking_by_booking_id(data.bookingId)
        
    
        if booking.status in [BookingStatusEnum.completed, BookingStatusEnum.cancelled]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot cancel {booking.status.value} booking"
            )
        
        # CHECK IF CANCELLATION RECORD ALREADY EXISTS
        existing_cancellation = self.db.query(BookingCancellation).filter(
            BookingCancellation.bookingId == data.bookingId
        ).first()
        
        if existing_cancellation:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Booking {data.bookingId} has already been cancelled on {existing_cancellation.cancelledAt}"
            )
        
    
        from app.services.payment_service import PaymentService
        from app.schemas.payments import PaymentTypeEnum
        
        payment_service = PaymentService(self.db)
        
        # Get all paid payments (initial + adjustments)
        all_payments = self.db.query(Payment).filter(
            Payment.bookingId == booking.bookingId,
            Payment.paymentStatus == PaymentStatusEnum.paid,
            Payment.paymentType.in_([PaymentTypeEnum.initial, PaymentTypeEnum.adjustment])
        ).all()
        
        total_paid = sum(payment.amount for payment in all_payments)
        
        # Calculate rental amount (total paid - security deposit)
        rental_amount = total_paid - booking.securityDeposit
        
    
        now = datetime.now(timezone.utc)
        
        booking_start = datetime.combine(
            booking.startDate,
            booking.startTime if booking.startTime else datetime.min.time()
        )
        
        if booking_start.tzinfo is None:
            booking_start = booking_start.replace(tzinfo=timezone.utc)
        
        time_until_booking = booking_start - now
        days_until_booking = time_until_booking.total_seconds() / 86400
        
        # Apply cancellation policy
        if booking.status.value == "in_progress":
            cancellation_fee_percentage = 100
            cancellation_fee = rental_amount
            refund_amount = booking.securityDeposit  # Only deposit refunded
            policy_applied = "Booking in progress (100% fee, deposit only refunded)"
            
        elif days_until_booking > 7:
            cancellation_fee_percentage = 10
            cancellation_fee = rental_amount * Decimal('0.10')
            refund_amount = (rental_amount - cancellation_fee) + booking.securityDeposit
            policy_applied = "More than 7 days before start (10% fee)"
            
        elif days_until_booking >= 3:
            cancellation_fee_percentage = 25
            cancellation_fee = rental_amount * Decimal('0.25')
            refund_amount = (rental_amount - cancellation_fee) + booking.securityDeposit
            policy_applied = "3-7 days before start (25% fee)"
            
        elif days_until_booking >= 1:
            cancellation_fee_percentage = 50
            cancellation_fee = rental_amount * Decimal('0.50')
            refund_amount = (rental_amount - cancellation_fee) + booking.securityDeposit
            policy_applied = "1-3 days before start (50% fee)"
            
        else:
            cancellation_fee_percentage = 100
            cancellation_fee = rental_amount
            refund_amount = booking.securityDeposit  # Only deposit refunded
            policy_applied = "Less than 24 hours before start (100% fee)"
        
        cancellation_fee = max(Decimal('0'), cancellation_fee).quantize(Decimal('0.01'))
        refund_amount = max(Decimal('0'), refund_amount).quantize(Decimal('0.01'))
        
        print(f"   Days Until Booking: {days_until_booking:.1f}")
        print(f"   Policy: {policy_applied}")
        print(f"   Cancellation Fee: ₹{cancellation_fee} ({cancellation_fee_percentage}%)")
        print(f"   Refund Amount: ₹{refund_amount}")
        
    
        cancellation = BookingCancellation(
            bookingId=data.bookingId,
            cancellationReason=data.cancellationReason,
            cancellationComments=data.cancellationComments,
            cancellationFee=cancellation_fee,
            refundAmount=refund_amount
        )
        
        self.db.add(cancellation)
        self.db.flush()
        
    
        refund_payment = None
        if refund_amount > 0:
            refund_payment = payment_service.create_payment(
                PaymentCreate(
                    bookingId=booking.bookingId,
                    userId=booking.userId,
                    amount=refund_amount,
                    currency=booking.currency,
                    paymentMethod="refund",
                    paymentGateway="system",
                    paymentType=PaymentTypeEnum.refund,
                    relatedActionId=cancellation.id,
                    description=f"Cancellation refund: {policy_applied}. Fee: ₹{cancellation_fee}",
                    depositAmount=min(refund_amount, booking.securityDeposit),
                    rentalAmount=max(Decimal('0'), refund_amount - booking.securityDeposit)
                ),
                current_user_id=user_id
            )
            
            print(f"Refund payment created: {refund_payment.paymentId}")
        
    
        booking.status = BookingStatusEnum.cancelled
        
        details = (
            f"Booking cancelled. Reason: {data.cancellationReason}. "
            f"Policy: {policy_applied}. "
            f"Total Paid: ₹{total_paid}. "
            f"Cancellation Fee: ₹{cancellation_fee} ({cancellation_fee_percentage}%). "
            f"Refund Amount: ₹{refund_amount}. "
            f"Days until booking: {days_until_booking:.1f}"
        )
        
        self._create_history(
            data.bookingId,
            BookingActionEnum.cancel,
            details,
            user_id
        )
        
        self.db.commit()
        self.db.refresh(cancellation)
        
        # Send notification (if enabled)
        if settings.NOTIFICATION_WEBSOCKET_ENABLED or settings.NOTIFICATION_EMAIL_ENABLED or settings.NOTIFICATION_SMS_ENABLED:
            try:
                import asyncio
                from app.core.database import mongo_db
                from app.services.notification_service import NotificationService
                
                async def send_notification():
                    notif_service = NotificationService(mongo_db, self.db)
                    await notif_service.notify_booking_cancelled(
                        booking_id=data.bookingId,
                        user_id=booking.userId,
                        refund_amount=float(refund_amount),
                        cancellation_fee=float(cancellation_fee),
                        policy_applied=policy_applied
                    )
                
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(send_notification())
                loop.close()
                
            except Exception as e:
                print(f"Notification error: {e}")
        
        print(f"Booking {data.bookingId} cancelled successfully")
        
    
        return {
            "id": cancellation.id,
            "bookingId": cancellation.bookingId,
            "cancellationReason": cancellation.cancellationReason,
            "cancellationComments": cancellation.cancellationComments,
            "cancellationFee": cancellation.cancellationFee,
            "refundAmount": cancellation.refundAmount,
            "cancelledAt": cancellation.cancelledAt,
            "refundPaymentId": refund_payment.paymentId if refund_payment else None,
            "refundStatus": "pending_admin_approval" if refund_amount > 0 else "no_refund",
            "policyApplied": policy_applied
        }

    def get_booking_history(self, booking_id: str):
        """
        Get booking history (audit trail)
        
        Returns all actions performed on a booking
        """
        from app.models.bookings import BookingHistory, BookingActionEnum
        from app.models.users import User, Admin
        
        # Verify booking exists
        booking = self.get_booking_by_booking_id(booking_id)
        
        # Get history records
        history_records = self.db.query(BookingHistory).filter(
            BookingHistory.bookingId == booking_id
        ).order_by(BookingHistory.timestamp.desc()).all()
        
        # Format response with user details
        history_list = []
        for record in history_records:
            # Get performer details
            performer = None
            performer_name = "System"
            performer_type = "system"
            
            if record.performedBy:
                # Try to find in users first
                user = self.db.query(User).filter(User.id == record.performedBy).first()
                if user:
                    performer_name = user.fullName
                    performer_type = "user"
                else:
                    # Try admins
                    admin = self.db.query(Admin).filter(Admin.id == record.performedBy).first()
                    if admin:
                        performer_name = admin.adminName
                        performer_type = "admin"
            
            history_list.append({
                "id": record.id,
                "bookingId": record.bookingId,
                "action": record.action.value,
                "details": record.details,
                "performedBy": record.performedBy,
                "performedByName": performer_name,
                "performedByType": performer_type,
                "timestamp": record.timestamp
            })
        
        return {
            "bookingId": booking_id,
            "totalRecords": len(history_list),
            "history": history_list
        }
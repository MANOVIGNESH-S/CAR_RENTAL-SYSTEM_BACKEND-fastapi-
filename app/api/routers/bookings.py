from fastapi import APIRouter, Depends, Query, HTTPException, status, Security
from sqlalchemy.orm import Session
from typing import Optional, List
from app.core.database import get_db
from app.core.security import require_admin, require_user, get_current_account
from app.models.users import User, Admin
from app.schemas.bookings import (
    BookingCreate, BookingUpdate, BookingResponse,
    BookingHistoryResponse, BookingExtensionCreate, BookingExtensionResponse,
    BookingRescheduleCreate, BookingRescheduleResponse,
    BookingCarChangeCreate, BookingCarChangeResponse,
    BookingCancellationCreate, BookingCancellationResponse,
    BookingStatusEnum, PaymentStatusEnum, PaginatedBookingsResponse
)
from app.services.booking_service import BookingService


router = APIRouter()


# ========== BOOKING CRUD ==========

@router.post("/", response_model=BookingResponse, status_code=201)
def create_booking(
    data: BookingCreate,
    offer_code: Optional[str] = Query(None, description="Offer code to apply (optional)"),
    account = Security(get_current_account, scopes=["bookings:write"]),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Create new booking
    
    **Requires:** `bookings:write` scope
    
    **Supports:**
    - Daily bookings (full days)
    - Hourly bookings (2-12 hours on same day)
    - Offer code application
    - Additional license for different drivers
    
    **Validations:**
    1. Vehicle must be available
    2. No booking conflicts (vehicle)
    3. No user overlap (same user can't book 2 cars for same time)
       - UNLESS using different additional license (family/friend driver)
    4. License must be verified
    5. Hourly: min 2 hours, max 12 hours, same day only
    """
    # Users can only book for themselves, admins can book for any user
    if isinstance(account, User):
        data.userId = account.id
    
    return BookingService(db).create_booking(data, account.id, offer_code)


@router.get("/", response_model=PaginatedBookingsResponse)
def list_bookings(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    status: Optional[BookingStatusEnum] = Query(None, description="Filter by status"),
    payment_status: Optional[PaymentStatusEnum] = Query(None, description="Filter by payment status"),
    user_id: Optional[int] = Query(None, description="Filter by user ID (admin only)"),
    vehicle_id: Optional[int] = Query(None, description="Filter by vehicle ID"),
    account = Security(get_current_account, scopes=["bookings:read"]),
    db: Session = Depends(get_db)
):
    """
    User/Admin: List bookings
    
    **Requires:** `bookings:read` scope
    
    **Behavior:**
    - Regular users: See ONLY their own bookings
    - Admins: See all bookings (can filter by user_id)
    """
    is_admin = isinstance(account, Admin)
    
    # Force current_user_id for non-admin users
    if not is_admin:
        current_user_id = account.id
        print(f"🔒 Regular user {account.id} accessing /bookings/")
    else:
        current_user_id = None
        print(f"👤 Admin {account.id} accessing /bookings/")
    
    return BookingService(db).list_bookings(
        page=page,
        page_size=page_size,
        status=status,
        payment_status=payment_status,
        user_id=user_id,  # Only works if is_admin=True
        vehicle_id=vehicle_id,
        is_admin=is_admin,
        current_user_id=current_user_id  # ← Forces filtering for users
    )


@router.get("/my-bookings", response_model=PaginatedBookingsResponse)
def get_my_bookings(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    status: Optional[BookingStatusEnum] = Query(None, description="Filter by status"),
    user = Security(get_current_account, scopes=["bookings:read"]),
    db: Session = Depends(get_db)
):
    """
    User: Get all MY bookings
    
    **Requires:** `bookings:read` scope
    
    **Note:** This endpoint is user-specific shortcut for /bookings/
    """
    # Ensure it's a user, not admin
    if not isinstance(user, User):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This endpoint is for users only. Admins should use /bookings/"
        )
    
    return BookingService(db).list_bookings(
        page=page,
        page_size=page_size,
        status=status,
        user_id=None,
        vehicle_id=None,
        is_admin=False,
        current_user_id=user.id  # Force user's own bookings
    )


@router.get("/{booking_id}", response_model=BookingResponse)
def get_booking(
    booking_id: int,
    account = Security(get_current_account, scopes=["bookings:read"]),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Get booking details
    
    **Requires:** `bookings:read` scope
    
    **Access:**
    - Users can only view their own bookings
    - Admins can view any booking
    """
    booking = BookingService(db).get_booking_by_id(booking_id)
    
    # Users can only view their own bookings
    if isinstance(account, User) and booking.userId != account.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own bookings"
        )
    
    return booking


@router.put("/{booking_id}", response_model=BookingResponse)
def update_booking(
    booking_id: int,
    data: BookingUpdate,
    account = Security(get_current_account, scopes=["bookings:write"]),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Update booking
    
    **Requires:** `bookings:write` scope
    
    **Access:**
    - Users can update their own bookings
    - Admins can update any booking
    """
    is_admin = isinstance(account, Admin)
    
    # Verify ownership for non-admin users
    if not is_admin:
        booking = BookingService(db).get_booking_by_id(booking_id)
        if booking.userId != account.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only update your own bookings"
            )
    
    return BookingService(db).update_booking(booking_id, data, account.id, is_admin)


@router.delete("/{booking_id}")
def delete_booking(
    booking_id: int,
    account = Security(get_current_account, scopes=["bookings:delete"]),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Cancel booking
    
    **Requires:** `bookings:delete` scope
    
    **Note:** Soft delete (sets status to cancelled)
    """
    is_admin = isinstance(account, Admin)
    
    # Verify ownership for non-admin users
    if not is_admin:
        booking = BookingService(db).get_booking_by_id(booking_id)
        if booking.userId != account.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only delete your own bookings"
            )
    
    return BookingService(db).delete_booking(booking_id, account.id, is_admin)


# ========== PICKUP & RETURN (ADMIN ONLY) ==========

@router.patch("/{booking_id}/pickup", response_model=BookingResponse)
def mark_booking_pickup(
    booking_id: str,
    admin = Security(get_current_account, scopes=["bookings:manage"]),
    db: Session = Depends(get_db)
):
    """
    Admin: Mark booking as picked up
    
    **Requires:** `bookings:manage` scope
    
    **Changes status:** confirmed → in_progress
    
    **Called when:**
    - Customer arrives to pick up vehicle
    - Admin verifies:
      - License validity
      - Payment confirmation
      - Vehicle condition
      - Collect security deposit
    """
    if not isinstance(admin, Admin):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return BookingService(db).mark_pickup(booking_id, admin.id)


@router.patch("/{booking_id}/return", response_model=BookingResponse)
def mark_booking_return(
    booking_id: str,
    admin = Security(get_current_account, scopes=["bookings:manage"]),
    db: Session = Depends(get_db)
):
    """
    Admin: Mark booking as returned
    
    **Requires:** `bookings:manage` scope
    
    **Changes status:** in_progress → completed
    
    **Called when:**
    - Customer returns vehicle
    - Admin verifies:
      - Vehicle condition (damages?)
      - Fuel level
      - Mileage
      - Calculate late fees (if any)
      - Refund security deposit
    """
    if not isinstance(admin, Admin):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return BookingService(db).mark_return(booking_id, admin.id)


# ========== OVERDUE MANAGEMENT (ADMIN ONLY) ==========

@router.get("/admin/overdue", response_model=List[BookingResponse])
def get_overdue_bookings(
    admin = Security(get_current_account, scopes=["bookings:manage"]),
    db: Session = Depends(get_db)
):
    """
    Admin: Get all overdue bookings
    
    **Requires:** `bookings:manage` scope
    
    **Returns bookings where:**
    - Status is in_progress
    - End date/time has passed
    
    **Used for:**
    - Sending reminders to customers
    - Calculating late fees
    - Tracking missing vehicles
    """
    if not isinstance(admin, Admin):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return BookingService(db).get_overdue_bookings()

@router.get("/{booking_id}/late-fee")
def calculate_late_fee(
    booking_id: str,
    admin = Security(get_current_account, scopes=["bookings:manage"]),
    db: Session = Depends(get_db)
):
    """
    Admin: Calculate late fee for overdue booking
    
    **Dynamic Calculation:**
    - Hourly: `vehicle.pricePerHour hours_late`
    - Daily: `vehicle.pricePerDay days_late`
    
    """
    if not isinstance(admin, Admin):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    booking = BookingService(db).get_booking_by_booking_id(booking_id)
    late_fee = BookingService(db).calculate_late_fee(booking)
    
    # Get vehicle details for response
    vehicle = booking.vehicle
    
    return {
        "bookingId": booking_id,
        "vehicleId": booking.vehicleId,
        "vehicleName": vehicle.name if vehicle else "Unknown",
        "bookingType": "hourly" if booking.isHourlyRate else "daily",
        "status": booking.status.value,
        "endDate": booking.endDate.isoformat(),
        "endTime": booking.endTime.isoformat() if booking.isHourlyRate else None,
        "vehicleRate": {
            "hourly": float(vehicle.pricePerHour) if vehicle else 0,
            "daily": float(vehicle.pricePerDay) if vehicle else 0
        },
        "lateFee": float(late_fee),
        "currency": booking.currency
    }

# ========== BOOKING MODIFICATIONS ==========

@router.post("/extend", response_model=BookingExtensionResponse, status_code=201)
def extend_booking(
    data: BookingExtensionCreate,
    account = Security(get_current_account, scopes=["bookings:write"]),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Extend booking end date
    
    **Requires:** `bookings:write` scope
    """
    # Verify ownership for non-admin users
    if isinstance(account, User):
        booking = BookingService(db).get_booking_by_booking_id(data.bookingId)
        if booking.userId != account.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only extend your own bookings"
            )
    
    return BookingService(db).extend_booking(data, account.id)


@router.post("/reschedule", response_model=BookingRescheduleResponse, status_code=201)
def reschedule_booking(
    data: BookingRescheduleCreate,
    account = Security(get_current_account, scopes=["bookings:write"]),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Reschedule booking dates
    
    **Requires:** `bookings:write` scope
    """
    # Verify ownership for non-admin users
    if isinstance(account, User):
        booking = BookingService(db).get_booking_by_booking_id(data.bookingId)
        if booking.userId != account.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only reschedule your own bookings"
            )
    
    return BookingService(db).reschedule_booking(data, account.id)


@router.post("/car-change", response_model=BookingCarChangeResponse, status_code=201)
def change_booking_car(
    data: BookingCarChangeCreate,
    account = Security(get_current_account, scopes=["bookings:write"]),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Change vehicle for a booking
    
    **Requires:** `bookings:write` scope
    """
    is_admin = isinstance(account, Admin)
    
    # Verify ownership for non-admin users
    if isinstance(account, User):
        booking = BookingService(db).get_booking_by_booking_id(data.bookingId)
        if booking.userId != account.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only request car changes for your own bookings"
            )
    
    return BookingService(db).change_car(data, account.id, is_admin=is_admin)


@router.post("/cancel", response_model=BookingCancellationResponse, status_code=201)
def cancel_booking_with_fee(
    data: BookingCancellationCreate,
    account = Security(get_current_account, scopes=["bookings:write"]),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Cancel booking with fee and refund calculation
    
    **Requires:** `bookings:write` scope
    """
    # Verify ownership for non-admin users
    if isinstance(account, User):
        booking = BookingService(db).get_booking_by_booking_id(data.bookingId)
        if booking.userId != account.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only cancel your own bookings"
            )
    
    return BookingService(db).cancel_booking(data, account.id)


# ========== BOOKING HISTORY ==========

from app.schemas.bookings import BookingHistoryListResponse

@router.get("/{booking_id}/history", response_model=BookingHistoryListResponse)
def get_booking_history(
    booking_id: str,
    account = Security(get_current_account, scopes=["bookings:read"]),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Get booking history
    
    Returns audit trail of all actions performed on a booking
    
    **Requires:** `bookings:read` scope
    
    **Access Control:**
    - Users: Can view history of their own bookings
    - Admins: Can view history of any booking
    """
    # Verify ownership for non-admin users
    if isinstance(account, User):
        booking = BookingService(db).get_booking_by_booking_id(booking_id)
        if booking.userId != account.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only view history of your own bookings"
            )
    
    return BookingService(db).get_booking_history(booking_id)


# ========== ADMIN SPECIFIC ENDPOINTS ==========

@router.patch("/{booking_id}/status", response_model=BookingResponse)
def update_booking_status(
    booking_id: int,
    status_value: BookingStatusEnum = Query(..., alias="status"),
    admin = Security(get_current_account, scopes=["bookings:manage"]),
    db: Session = Depends(get_db)
):
    """
    Admin: Update booking status
    
    **Requires:** `bookings:manage` scope
    """
    if not isinstance(admin, Admin):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return BookingService(db).update_booking(
        booking_id,
        BookingUpdate(status=status_value),
        admin.id,
        is_admin=True
    )


@router.patch("/{booking_id}/payment-status", response_model=BookingResponse)
def update_payment_status(
    booking_id: int,
    payment_status_value: PaymentStatusEnum = Query(..., alias="payment_status"),
    admin = Security(get_current_account, scopes=["bookings:manage"]),
    db: Session = Depends(get_db)
):
    """
    Admin: Update payment status
    
    **Requires:** `bookings:manage` scope
    """
    if not isinstance(admin, Admin):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return BookingService(db).update_booking(
        booking_id,
        BookingUpdate(paymentStatus=payment_status_value),
        admin.id,
        is_admin=True
    )


@router.get("/vehicle/{vehicle_id}/bookings", response_model=PaginatedBookingsResponse)
def get_vehicle_bookings(
    vehicle_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    status: Optional[BookingStatusEnum] = None,
    admin = Security(get_current_account, scopes=["bookings:read"]),
    db: Session = Depends(get_db)
):
    """
    Admin: Get all bookings for a specific vehicle
    
    **Requires:** `bookings:read` scope
    """
    if not isinstance(admin, Admin):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return BookingService(db).list_bookings(
        page=page,
        page_size=page_size,
        status=status,
        vehicle_id=vehicle_id,
        is_admin=True,
        current_user_id=None
    )


@router.get("/user/{user_id}/bookings", response_model=PaginatedBookingsResponse)
def get_user_bookings(
    user_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    status: Optional[BookingStatusEnum] = None,
    admin = Security(get_current_account, scopes=["bookings:read"]),
    db: Session = Depends(get_db)
):
    """
    Admin: Get all bookings for ANY user
    
    **Requires:** `bookings:read` scope
    """
    if not isinstance(admin, Admin):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return BookingService(db).list_bookings(
        page=page,
        page_size=page_size,
        status=status,
        user_id=user_id,
        is_admin=True,
        current_user_id=None
    )
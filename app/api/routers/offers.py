from fastapi import APIRouter, Depends, Query, HTTPException, status, Path
from sqlalchemy.orm import Session
from typing import Optional
from decimal import Decimal
from app.core.database import get_db
from app.core.security import require_admin, require_user, get_current_account
from app.models.users import User, Admin
from app.models.offers import DiscountTypeEnum
from app.schemas.offers import (
    OfferCreate, OfferUpdate, OfferResponse,
    UserOfferUsageCreate, UserOfferUsageResponse
)
from app.services.offer_service import OfferService

router = APIRouter()


# ========== OFFER MANAGEMENT (ADMIN) ==========

@router.post("/", response_model=OfferResponse, status_code=201)
def create_offer(
    data: OfferCreate,
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Create new offer/promo code
    
    Create promotional offers with:
    - Unique code (e.g., SUMMER2025)
    - Discount type (flat/percentage)
    - Discount value
    - Minimum booking amount
    - Maximum discount cap (for percentage)
    - Validity period
    - Usage limit
    
    Examples:
    - Flat: ₹500 off on bookings above ₹5000
    - Percentage: 20% off up to ₹1000
    """
    return OfferService(db).create_offer(data, is_admin=True)


@router.get("/")  
def list_offers(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    discount_type: Optional[DiscountTypeEnum] = Query(None, description="Filter by discount type"),
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: List all offers
    
    Users: See only active and valid offers
    Admins: See all offers with filters
    
    Filters (admin only):
    - is_active: true/false
    - discount_type: flat/percentage
    """
    is_admin = isinstance(account, Admin)
    
    result = OfferService(db).list_offers(
        page=page,
        page_size=page_size,
        is_active=is_active,
        discount_type=discount_type,
        is_admin=is_admin
    )
    
    return {
        "total": result["total"],
        "page": result["page"],
        "page_size": result["page_size"],
        "total_pages": result["total_pages"],
        "offers": [OfferResponse.model_validate(offer) for offer in result["offers"]]
    }


@router.get("/active")
def get_active_offers(db: Session = Depends(get_db)):
    """
    Public: Get all currently active and valid offers
    
    Returns offers that:
    - Are active (isActive = true)
    - Are within validity period
    - Sorted by discount value (highest first)
    
    Use this for displaying available offers to users.
    """
    offers = OfferService(db).get_active_offers()
    return [OfferResponse.model_validate(offer) for offer in offers]


@router.get("/{offer_id}", response_model=OfferResponse)
def get_offer(
    offer_id: int = Path(..., description="Offer ID"),
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Get offer details by ID
    """
    return OfferService(db).get_offer_by_id(offer_id)


@router.get("/code/{code}", response_model=OfferResponse)
def get_offer_by_code(
    code: str = Path(..., description="Offer code (case-insensitive)"),
    db: Session = Depends(get_db)
):
    """
    Public: Get offer details by code
    
    Useful for validating offer codes before applying.
    Code is case-insensitive.
    """
    return OfferService(db).get_offer_by_code(code)


@router.put("/{offer_id}", response_model=OfferResponse)
def update_offer(
    offer_id: int = Path(..., description="Offer ID"),
    data: OfferUpdate = None,
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Update offer details
    
    Can update:
    - Title, description
    - Discount value
    - Minimum booking amount
    - Max discount
    - Validity dates
    - Usage limit
    - Active status
    
    Note: Cannot change offer code
    """
    return OfferService(db).update_offer(offer_id, data, is_admin=True)


@router.delete("/{offer_id}")
def delete_offer(
    offer_id: int = Path(..., description="Offer ID"),
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Delete offer
    
    Can only delete offers that haven't been used.
    For used offers, set isActive=false instead.
    """
    return OfferService(db).delete_offer(offer_id, is_admin=True)


@router.patch("/{offer_id}/toggle")
def toggle_offer_status(
    offer_id: int = Path(..., description="Offer ID"),
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Activate/deactivate offer
    
    Toggle between active and inactive status.
    Inactive offers cannot be applied to new bookings.
    """
    return OfferService(db).toggle_offer_status(offer_id, is_admin=True)


# ========== OFFER VALIDATION & APPLICATION ==========

@router.post("/validate")
def validate_offer(
    code: str = Query(..., description="Offer code to validate"),
    booking_amount: Decimal = Query(..., gt=0, description="Booking amount"),
    user = Depends(require_user),
    db: Session = Depends(get_db)
):
    """
    User: Validate if offer can be applied
    
    Checks:
    1. Offer exists and is active
    2. Offer is within validity period
    3. User hasn't exceeded usage limit
    4. Booking amount meets minimum requirement
    5. Offer hasn't reached total usage limit
    
    Returns:
    - Offer details
    - Discount amount
    - Final amount after discount
    
    Does NOT create usage record (use /apply for that)
    """
    offer = OfferService(db).validate_offer(code, user.id, booking_amount)
    discount = OfferService(db).calculate_discount(offer, booking_amount)
    
    return {
        "valid": True,
        "offer": offer,
        "discount_amount": float(discount),
        "original_amount": float(booking_amount),
        "final_amount": float(booking_amount - discount),
        "message": f"Offer '{code}' applied successfully! You save ₹{discount}"
    }


@router.post("/apply")
def apply_offer(
    code: str = Query(..., description="Offer code to apply"),
    booking_id: str = Query(..., description="Booking ID"),
    booking_amount: Decimal = Query(..., gt=0, description="Booking amount"),
    user = Depends(require_user),
    db: Session = Depends(get_db)
):
    """
    User: Apply offer to booking
    
    Process:
    1. Validates offer
    2. Calculates discount
    3. Creates usage record
    4. Increments offer used count
    
    Returns:
    - Offer details
    - Discount applied
    - Final amount
    - Usage record
    
    Note: Call this during booking creation/payment
    """
    return OfferService(db).apply_offer(code, user.id, booking_id, booking_amount)


# ========== USER OFFER USAGE ==========

@router.get("/usage/me")
def get_my_offer_usage(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    user = Depends(require_user),
    db: Session = Depends(get_db)
):
    """
    User: Get my offer usage history
    
    Shows all offers I've used with:
    - Offer details
    - Booking ID
    - Discount received
    - Date used
    """
    return OfferService(db).get_user_offer_usage(user.id, page, page_size)


@router.get("/usage/user/{user_id}")
def get_user_offer_usage(
    user_id: int = Path(..., description="User ID"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Get user's offer usage history
    
    View all offers used by a specific user.
    """
    return OfferService(db).get_user_offer_usage(user_id, page, page_size)


# ========== STATISTICS (ADMIN) ==========

@router.get("/{offer_id}/stats")
def get_offer_statistics(
    offer_id: int = Path(..., description="Offer ID"),
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Get usage statistics for specific offer
    
    Returns:
    - Total usage count
    - Total discount given
    - Unique users who used it
    - Remaining usage (if limit set)
    
    Useful for analyzing offer performance.
    """
    return OfferService(db).get_offer_usage_stats(offer_id, is_admin=True)


@router.get("/statistics/overview")
def get_offers_overview(
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Get overall offers statistics
    
    Returns:
    - Total offers created
    - Active offers count
    - Total usage across all offers
    - Total discount given
    - Top 5 most used offers
    
    Dashboard overview for offer performance.
    """
    result = OfferService(db).get_offers_statistics(is_admin=True)
    
    return {
        "total_offers": result["total_offers"],
        "active_offers": result["active_offers"],
        "total_usage": result["total_usage"],
        "total_discount_given": result["total_discount_given"],
        "most_used_offers": [OfferResponse.model_validate(offer) for offer in result["most_used_offers"]]
    }
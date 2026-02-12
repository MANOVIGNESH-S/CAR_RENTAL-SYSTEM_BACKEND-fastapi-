from fastapi import APIRouter, Depends, Query, HTTPException, status, Path
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.core.security import require_admin, require_user, get_current_account
from app.models.users import User, Admin
from app.schemas.loyalty import (
    LoyaltyAccountCreate, LoyaltyAccountUpdate, LoyaltyAccountResponse,
    PointsTransactionCreate, PointsTransactionResponse,
    ReferralCreate, ReferralUpdate, ReferralResponse
)
from app.services.loyalty_service import LoyaltyService
from sqlalchemy import func


router = APIRouter()


# ========== LOYALTY ACCOUNT ==========

@router.post("/accounts", response_model=LoyaltyAccountResponse, status_code=201)
def create_loyalty_account(
    data: LoyaltyAccountCreate,
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Create loyalty account
    
    Automatically created when user registers.
    Generates unique referral code.
    
    Initial state:
    - Bronze membership
    - 0 points
    - Unique referral code
    """
    is_admin = isinstance(account, Admin)
    
    # Non-admin users can only create their own loyalty account
    if not is_admin and data.userId != account.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only create your own loyalty account"
        )
    
    return LoyaltyService(db).create_loyalty_account(data)


@router.get("/accounts/me", response_model=LoyaltyAccountResponse)
def get_my_loyalty_account(
    user = Depends(require_user),
    db: Session = Depends(get_db)
):
    """
    User: Get my loyalty account
    
    Shows:
    - Current points balance
    - Total earned/redeemed
    - Membership level
    - Referral code
    - Total successful referrals
    """
    return LoyaltyService(db).get_loyalty_account(user.id)


@router.get("/accounts/{user_id}", response_model=LoyaltyAccountResponse)
def get_loyalty_account(
    user_id: int = Path(..., description="User ID"),
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Get loyalty account by user ID
    
    Users can only view their own account.
    Admins can view any account.
    """
    is_admin = isinstance(account, Admin)
    
    # Non-admin users can only view their own account
    if not is_admin and user_id != account.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own loyalty account"
        )
    
    return LoyaltyService(db).get_loyalty_account(user_id)


@router.get("/accounts/code/{referral_code}", response_model=LoyaltyAccountResponse)
def get_loyalty_account_by_code(
    referral_code: str = Path(..., description="Referral code"),
    db: Session = Depends(get_db)
):
    """
    Public: Get loyalty account by referral code
    
    Used when someone clicks a referral link.
    Shows referrer's basic info.
    """
    return LoyaltyService(db).get_loyalty_account_by_referral_code(referral_code)


@router.get("/accounts/me/benefits")
def get_my_membership_benefits(
    user = Depends(require_user),
    db: Session = Depends(get_db)
):
    """
    User: Get my current membership benefits
    
    Returns:
    - Membership level details
    - Points range for current level
    - Earn rate bonus percentage
    - List of benefits
    """
    account = LoyaltyService(db).get_loyalty_account(user.id)
    return LoyaltyService(db).get_membership_benefits(account.membershipLevel)


# ========== POINTS MANAGEMENT ==========

@router.post("/points/add")
def add_points(
    user_id: int = Query(..., description="User ID"),
    points: int = Query(..., ge=1, description="Points to add"),
    reason: str = Query(..., description="Reason for adding points"),
    related_id: Optional[str] = Query(None, description="Related booking/transaction ID"),
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Add points to user account
    
    Use cases:
    - Bonus points for promotions
    - Compensation for issues
    - Special rewards
    
    Automatically updates:
    - Current points balance
    - Total earned
    - Membership level (if threshold crossed)
    """
    result = LoyaltyService(db).add_points(user_id, points, reason, related_id)
    
    return {
        "message": f"Successfully added {points} points",
        "account": result["account"],
        "transaction": result["transaction"]
    }


@router.post("/points/redeem")
def redeem_points(
    points: int = Query(..., ge=1, description="Points to redeem"),
    reason: str = Query(..., description="Reason for redemption"),
    related_id: Optional[str] = Query(None, description="Related booking/offer ID"),
    user = Depends(require_user),
    db: Session = Depends(get_db)
):
    """
    User: Redeem points for discounts/rewards
    
    Use cases:
    - Apply discount on booking
    - Redeem for free services
    - Exchange for vouchers
    
    Automatically updates:
    - Current points balance (decreased)
    - Total redeemed
    
    **Note:** Points cannot be redeemed if insufficient balance
    """
    result = LoyaltyService(db).redeem_points(user.id, points, reason, related_id)
    
    return {
        "message": f"Successfully redeemed {points} points",
        "account": result["account"],
        "transaction": result["transaction"]
    }


@router.get("/points/history")
def get_points_history(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    user = Depends(require_user),
    db: Session = Depends(get_db)
):
    """
    User: Get my points transaction history
    
    Shows all earned and redeemed points with:
    - Transaction date
    - Type (earned/redeemed)
    - Points amount
    - Reason
    - Related booking/transaction ID
    
    Sorted by newest first.
    """
    return LoyaltyService(db).get_points_history(user.id, page, page_size)


@router.get("/points/history/{user_id}")
def get_user_points_history(
    user_id: int = Path(..., description="User ID"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Get user's points transaction history
    
    View complete points history for any user.
    """
    return LoyaltyService(db).get_points_history(user_id, page, page_size)


# ========== REFERRALS ==========

@router.post("/referrals", response_model=ReferralResponse, status_code=201)
def create_referral(
    referee_email: str = Query(..., description="Email of person being referred"),
    user = Depends(require_user),
    db: Session = Depends(get_db)
):
    """
    User: Send referral to friend
    
    Creates a pending referral record.
    
    Process:
    1. User shares their referral code/link
    2. Friend clicks link with email
    3. Referral record created (status: pending)
    4. Friend signs up → signupDate set
    5. Friend makes first booking → 100 points awarded
    
    **Requirements:**
    - Referee email must not be registered yet
    - Referee cannot be already referred
    """
    return LoyaltyService(db).create_referral(user.id, referee_email)


@router.get("/referrals/me")
def get_my_referrals(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    user = Depends(require_user),
    db: Session = Depends(get_db)
):
    """
    User: Get my referral history
    
    Shows all people I referred:
    - Referee email
    - Signup date (if signed up)
    - First booking date (if booked)
    - Points earned from referral
    - Status (pending/completed)
    """
    return LoyaltyService(db).get_my_referrals(user.id, page, page_size)


@router.get("/referrals/{user_id}")
def get_user_referrals(
    user_id: int = Path(..., description="User ID"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Get user's referral history
    
    View all referrals made by a specific user.
    """
    return LoyaltyService(db).get_my_referrals(user_id, page, page_size)


@router.patch("/referrals/complete-signup")
def complete_referral_signup(
    referee_email: str = Query(..., description="Email of person who signed up"),
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    System/Admin: Mark referral as signed up
    
    Called automatically when referee completes registration.
    Sets signupDate.
    
    **Note:** This is typically called by the registration endpoint,
    not manually by admin.
    """
    referral = LoyaltyService(db).complete_referral_signup(referee_email)
    
    if referral:
        return {
            "message": "Referral signup completed",
            "referral": referral
        }
    else:
        return {"message": "No pending referral found for this email"}


@router.patch("/referrals/complete-booking")
def complete_referral_booking(
    referee_user_id: int = Query(..., description="Referee user ID"),
    booking_id: str = Query(..., description="Booking ID"),
    booking_amount: float = Query(..., description="Booking amount"),
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    System/Admin: Complete referral when referee makes first booking
    
    Awards 100 points to referrer when:
    - Referee makes their first booking
    - Booking is confirmed and paid
    
    Process:
    1. Find pending referral for referee
    2. Update referral status → completed
    3. Set firstBookingDate
    4. Award 100 points to referrer
    5. Increment referrer's totalReferrals count
    6. Create points transaction
    
    **Note:** This is typically called by the booking service,
    not manually by admin.
    """
    referral = LoyaltyService(db).complete_referral_booking(
        referee_user_id, booking_id, booking_amount
    )
    
    if referral:
        return {
            "message": f"Referral completed! 100 points awarded to referrer.",
            "referral": referral
        }
    else:
        return {"message": "No pending referral found or already completed"}


# ========== ADMIN - STATISTICS ==========

@router.get("/statistics/overview")
def get_loyalty_statistics(
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Get loyalty program statistics
    
    Returns:
    - Total loyalty accounts
    - Breakdown by membership level
    - Total points issued
    - Total points redeemed
    - Total active referrals
    - Top referrers
    """
    from app.models.loyalty import LoyaltyAccount, PointsTransaction, Referral, MembershipLevelEnum
    
    total_accounts = db.query(LoyaltyAccount).count()
    
    bronze_count = db.query(LoyaltyAccount).filter(
        LoyaltyAccount.membershipLevel == MembershipLevelEnum.bronze
    ).count()
    
    silver_count = db.query(LoyaltyAccount).filter(
        LoyaltyAccount.membershipLevel == MembershipLevelEnum.silver
    ).count()
    
    gold_count = db.query(LoyaltyAccount).filter(
        LoyaltyAccount.membershipLevel == MembershipLevelEnum.gold
    ).count()
    
    platinum_count = db.query(LoyaltyAccount).filter(
        LoyaltyAccount.membershipLevel == MembershipLevelEnum.platinum
    ).count()
    
    total_points_issued = db.query(func.sum(LoyaltyAccount.totalEarned)).scalar() or 0
    total_points_redeemed = db.query(func.sum(LoyaltyAccount.totalRedeemed)).scalar() or 0
    
    from app.models.loyalty import ReferralStatusEnum
    total_referrals = db.query(Referral).count()
    completed_referrals = db.query(Referral).filter(
        Referral.status == ReferralStatusEnum.completed
    ).count()
    
    return {
        "total_accounts": total_accounts,
        "membership_breakdown": {
            "bronze": bronze_count,
            "silver": silver_count,
            "gold": gold_count,
            "platinum": platinum_count
        },
        "points_summary": {
            "total_issued": total_points_issued,
            "total_redeemed": total_points_redeemed,
            "outstanding": total_points_issued - total_points_redeemed
        },
        "referrals_summary": {
            "total": total_referrals,
            "completed": completed_referrals,
            "pending": total_referrals - completed_referrals
        }
    }
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from fastapi import HTTPException, status
from app.models.loyalty import (
    LoyaltyAccount, PointsTransaction, Referral,
    MembershipLevelEnum, PointsTypeEnum, ReferralStatusEnum
)
from app.models.users import User
from app.schemas.loyalty import (
    LoyaltyAccountCreate, LoyaltyAccountUpdate,
    PointsTransactionCreate, ReferralCreate, ReferralUpdate
)
from datetime import datetime
from typing import Optional
import random
import string
import math


class LoyaltyService:
    def __init__(self, db: Session):
        self.db = db
    
    # ========== LOYALTY ACCOUNT ==========
    
    def create_loyalty_account(self, data: LoyaltyAccountCreate):
        """Create loyalty account for new user"""
        # Verify user exists
        user = self.db.query(User).filter(User.id == data.userId).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with ID {data.userId} not found"
            )
        
        # Check if loyalty account already exists
        existing = self.db.query(LoyaltyAccount).filter(
            LoyaltyAccount.userId == data.userId
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Loyalty account already exists for user ID {data.userId}"
            )
        
        # Generate unique referral code
        referral_code = data.referralCode if hasattr(data, 'referralCode') and data.referralCode else self._generate_referral_code()
        
        # Ensure referral code is unique
        while self.db.query(LoyaltyAccount).filter(LoyaltyAccount.referralCode == referral_code).first():
            referral_code = self._generate_referral_code()
        
        loyalty_account = LoyaltyAccount(
            userId=data.userId,
            referralCode=referral_code,
            currentPoints=0,
            totalEarned=0,
            totalRedeemed=0,
            membershipLevel=MembershipLevelEnum.bronze,
            totalReferrals=0
        )
        
        self.db.add(loyalty_account)
        self.db.commit()
        self.db.refresh(loyalty_account)
        
        return loyalty_account
    
    def get_loyalty_account(self, user_id: int):
        """Get loyalty account by user ID"""
        account = self.db.query(LoyaltyAccount).filter(
            LoyaltyAccount.userId == user_id
        ).first()
        
        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Loyalty account not found for user ID {user_id}"
            )
        
        return account
    
    def get_loyalty_account_by_referral_code(self, referral_code: str):
        """Get loyalty account by referral code"""
        account = self.db.query(LoyaltyAccount).filter(
            LoyaltyAccount.referralCode == referral_code
        ).first()
        
        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Loyalty account with referral code '{referral_code}' not found"
            )
        
        return account
    
    def add_points(self, user_id: int, points: int, reason: str, related_id: Optional[str] = None):
        """Add points to user's loyalty account"""
        account = self.get_loyalty_account(user_id)
        
        if points <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Points must be positive"
            )
        
        # Update loyalty account
        account.currentPoints += points
        account.totalEarned += points
        
        # Update membership level
        account.membershipLevel = self._calculate_membership_level(account.totalEarned)
        
        # Create points transaction
        transaction = PointsTransaction(
            userId=user_id,
            type=PointsTypeEnum.earned,
            points=points,
            reason=reason,
            relatedId=related_id
        )
        
        self.db.add(transaction)
        self.db.commit()
        self.db.refresh(account)
        self.db.refresh(transaction)
        
        return {
            "account": account,
            "transaction": transaction
        }
    
    def redeem_points(self, user_id: int, points: int, reason: str, related_id: Optional[str] = None):
        """Redeem points from user's loyalty account"""
        account = self.get_loyalty_account(user_id)
        
        if points <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Points must be positive"
            )
        
        if account.currentPoints < points:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient points. Available: {account.currentPoints}, Required: {points}"
            )
        
        # Update loyalty account
        account.currentPoints -= points
        account.totalRedeemed += points
        
        # Create points transaction
        transaction = PointsTransaction(
            userId=user_id,
            type=PointsTypeEnum.redeemed,
            points=points,
            reason=reason,
            relatedId=related_id
        )
        
        self.db.add(transaction)
        self.db.commit()
        self.db.refresh(account)
        self.db.refresh(transaction)
        
        return {
            "account": account,
            "transaction": transaction
        }
    
    def get_points_history(self, user_id: int, page: int = 1, page_size: int = 10):
        """Get user's points transaction history"""
        query = self.db.query(PointsTransaction).filter(
            PointsTransaction.userId == user_id
        ).order_by(PointsTransaction.transactionDate.desc())
        
        total = query.count()
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        offset = (page - 1) * page_size
        
        transactions = query.offset(offset).limit(page_size).all()
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "transactions": transactions
        }
    
    # ========== REFERRALS ==========
    
    def create_referral(self, referrer_id: int, referee_email: str):
        """Create referral when referrer shares code"""
        # Get referrer's loyalty account
        referrer_account = self.get_loyalty_account(referrer_id)
        
        # Check if referee email already registered
        existing_user = self.db.query(User).filter(User.email == referee_email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"User with email '{referee_email}' already exists"
            )
        
        # Check if referee already referred
        existing_referral = self.db.query(Referral).filter(
            Referral.refereeEmail == referee_email
        ).first()
        
        if existing_referral:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"'{referee_email}' has already been referred"
            )
        
        # Create referral
        referral = Referral(
            referrerId=referrer_id,
            refereeEmail=referee_email,
            referralCode=referrer_account.referralCode,
            status=ReferralStatusEnum.pending,
            pointsEarned=0
        )
        
        self.db.add(referral)
        self.db.commit()
        self.db.refresh(referral)
        
        return referral
    
    def complete_referral_signup(self, referee_email: str):
        """Mark referral as signed up"""
        referral = self.db.query(Referral).filter(
            Referral.refereeEmail == referee_email,
            Referral.status == ReferralStatusEnum.pending
        ).first()
        
        if referral:
            referral.signupDate = datetime.utcnow()
            self.db.commit()
            self.db.refresh(referral)
        
        return referral
    
    def complete_referral_booking(self, referee_user_id: int, booking_id: str, booking_amount: float):
        """
        Complete referral when referee makes first booking
        Awards 100 points to referrer
        """
        # Get referee user
        referee = self.db.query(User).filter(User.id == referee_user_id).first()
        if not referee:
            return None
        
        # Find pending referral
        referral = self.db.query(Referral).filter(
            Referral.refereeEmail == referee.email,
            Referral.status == ReferralStatusEnum.pending
        ).first()
        
        if not referral:
            return None
        
        # Update referral
        referral.firstBookingDate = datetime.utcnow()
        referral.status = ReferralStatusEnum.completed
        referral.pointsEarned = 100  # Fixed referral bonus
        
        # Award points to referrer
        self.add_points(
            user_id=referral.referrerId,
            points=100,
            reason=f"Referral bonus - {referee.fullName}",
            related_id=str(referral.id)
        )
        
        # Update referrer's total referrals
        referrer_account = self.get_loyalty_account(referral.referrerId)
        referrer_account.totalReferrals += 1
        
        self.db.commit()
        self.db.refresh(referral)
        
        return referral
    
    def get_my_referrals(self, user_id: int, page: int = 1, page_size: int = 10):
        """Get user's referrals"""
        query = self.db.query(Referral).filter(
            Referral.referrerId == user_id
        ).order_by(Referral.id.desc())
        
        total = query.count()
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        offset = (page - 1) * page_size
        
        referrals = query.offset(offset).limit(page_size).all()
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "referrals": referrals
        }
    
    # ========== HELPER METHODS ==========
    
    def _generate_referral_code(self) -> str:
        """Generate unique 8-character referral code"""
        characters = string.ascii_uppercase + string.digits
        return ''.join(random.choices(characters, k=8))
    
    def _calculate_membership_level(self, total_earned: int) -> MembershipLevelEnum:
        """
        Calculate membership level based on total points earned
        
        Bronze: 0 - 499
        Silver: 500 - 999
        Gold: 1000 - 4999
        Platinum: 5000+
        """
        if total_earned >= 5000:
            return MembershipLevelEnum.platinum
        elif total_earned >= 1000:
            return MembershipLevelEnum.gold
        elif total_earned >= 500:
            return MembershipLevelEnum.silver
        else:
            return MembershipLevelEnum.bronze
    
    def get_membership_benefits(self, level: MembershipLevelEnum) -> dict:
        """Get benefits for membership level"""
        benefits = {
            MembershipLevelEnum.bronze: {
                "level": "Bronze",
                "points_range": "0 - 499",
                "earn_rate_bonus": "0%",
                "benefits": ["Basic access"]
            },
            MembershipLevelEnum.silver: {
                "level": "Silver",
                "points_range": "500 - 999",
                "earn_rate_bonus": "2%",
                "benefits": ["2% extra earn rate"]
            },
            MembershipLevelEnum.gold: {
                "level": "Gold",
                "points_range": "1000 - 4999",
                "earn_rate_bonus": "5%",
                "benefits": ["5% extra earn rate"]
            },
            MembershipLevelEnum.platinum: {
                "level": "Platinum",
                "points_range": "5000+",
                "earn_rate_bonus": "10%",
                "benefits": ["10% extra earn rate", "Early access to offers"]
            }
        }
        
        return benefits.get(level, benefits[MembershipLevelEnum.bronze])
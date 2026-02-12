from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from fastapi import HTTPException, status
from app.models.offers import Offer, UserOfferUsage, DiscountTypeEnum
from app.models.users import User
from app.models.bookings import Booking
from app.schemas.offers import (
    OfferCreate, OfferUpdate, UserOfferUsageCreate
)
from datetime import datetime, timezone 
from decimal import Decimal
from typing import Optional
import math


class OfferService:
    def __init__(self, db: Session):
        self.db = db
    
    # ========== HELPER METHOD ==========
    
    @staticmethod
    def get_current_time():
        """Get current UTC time with timezone awareness"""
        return datetime.now(timezone.utc)
    
    # ========== OFFER CRUD ==========
    
    def create_offer(self, data: OfferCreate, is_admin: bool = False):
        """Create new offer/promo code (admin only)"""
        if not is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can create offers"
            )
        
        # Check if code already exists
        existing = self.db.query(Offer).filter(
            func.lower(Offer.code) == data.code.lower()
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Offer code '{data.code}' already exists"
            )
        
        # Validate dates
        if data.validTo <= data.validFrom:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Valid to date must be after valid from date"
            )
        
        # Validate discount value
        if data.discountType == DiscountTypeEnum.percentage and data.discountValue > 100:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Percentage discount cannot exceed 100%"
            )
        
        offer = Offer(**data.model_dump())
        
        self.db.add(offer)
        self.db.commit()
        self.db.refresh(offer)
        
        return offer
    
    def get_offer_by_id(self, offer_id: int):
        """Get offer by ID"""
        offer = self.db.query(Offer).filter(Offer.id == offer_id).first()
        if not offer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Offer with ID {offer_id} not found"
            )
        return offer
    
    def get_offer_by_code(self, code: str):
        """Get offer by code"""
        offer = self.db.query(Offer).filter(
            func.lower(Offer.code) == code.lower()
        ).first()
        
        if not offer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Offer code '{code}' not found"
            )
        
        return offer
    
    def update_offer(self, offer_id: int, data: OfferUpdate, is_admin: bool = False):
        """Update offer (admin only)"""
        if not is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can update offers"
            )
        
        offer = self.get_offer_by_id(offer_id)
        
        update_data = data.model_dump(exclude_unset=True)
        
        # Validate dates if provided
        valid_from = update_data.get('validFrom', offer.validFrom)
        valid_to = update_data.get('validTo', offer.validTo)
        
        if valid_to <= valid_from:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Valid to date must be after valid from date"
            )
        
        # Validate percentage discount
        if 'discountValue' in update_data:
            if offer.discountType == DiscountTypeEnum.percentage and update_data['discountValue'] > 100:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Percentage discount cannot exceed 100%"
                )
        
        for field, value in update_data.items():
            setattr(offer, field, value)
        
        self.db.commit()
        self.db.refresh(offer)
        
        return offer
    
    def delete_offer(self, offer_id: int, is_admin: bool = False):
        """Delete offer (admin only)"""
        if not is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can delete offers"
            )
        
        offer = self.get_offer_by_id(offer_id)
        
        # Check if offer has been used
        if offer.usedCount > 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot delete offer that has been used {offer.usedCount} times. Set isActive=False instead."
            )
        
        self.db.delete(offer)
        self.db.commit()
        
        return {"message": f"Offer '{offer.code}' deleted successfully"}
    
    def toggle_offer_status(self, offer_id: int, is_admin: bool = False):
        """Activate/deactivate offer (admin only)"""
        if not is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can toggle offer status"
            )
        
        offer = self.get_offer_by_id(offer_id)
        
        offer.isActive = not offer.isActive
        
        self.db.commit()
        self.db.refresh(offer)
        
        status_text = "activated" if offer.isActive else "deactivated"
        
        return {
            "message": f"Offer '{offer.code}' {status_text} successfully",
            "offer": offer
        }
    
    # ========== OFFER LISTING ==========
    
    def list_offers(
        self,
        page: int = 1,
        page_size: int = 10,
        is_active: Optional[bool] = None,
        discount_type: Optional[DiscountTypeEnum] = None,
        is_admin: bool = False
    ):
        """List all offers with filters"""
        query = self.db.query(Offer)
        
        # Apply filters
        if is_active is not None:
            query = query.filter(Offer.isActive == is_active)
        
        if discount_type:
            query = query.filter(Offer.discountType == discount_type)
        
        # : Use timezone-aware datetime
        now = self.get_current_time()
        
        # Non-admin users only see active offers
        if not is_admin:
            query = query.filter(Offer.isActive == True)
            query = query.filter(Offer.validFrom <= now)
            query = query.filter(Offer.validTo >= now)
        
        # Sort by newest first
        query = query.order_by(Offer.createdAt.desc())
        
        # Pagination
        total = query.count()
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        offset = (page - 1) * page_size
        
        offers = query.offset(offset).limit(page_size).all()
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "offers": offers
        }
    
    def get_active_offers(self):
        """Get all currently active and valid offers"""
        # : Use timezone-aware datetime
        now = self.get_current_time()
        
        offers = self.db.query(Offer).filter(
            Offer.isActive == True,
            Offer.validFrom <= now,
            Offer.validTo >= now
        ).order_by(Offer.discountValue.desc()).all()
        
        return offers
    
    # ========== OFFER VALIDATION & APPLICATION ==========
    
    def validate_offer(self, code: str, user_id: int, booking_amount: Decimal):
        """
        Validate if offer can be applied
        
        Checks:
        1. Offer exists
        2. Offer is active
        3. Offer is valid (date range)
        4. User hasn't exceeded personal usage
        5. Offer hasn't exceeded total usage limit
        6. Booking amount meets minimum requirement
        """
        offer = self.get_offer_by_code(code)
        
        # Check if active
        if not offer.isActive:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Offer code '{code}' is no longer active"
            )
        
        # : Use timezone-aware datetime for comparison
        now = self.get_current_time()
        
        # Ensure database datetimes are timezone-aware
        valid_from = offer.validFrom
        valid_to = offer.validTo
        
        # If database datetimes are naive, make them aware
        if valid_from.tzinfo is None:
            valid_from = valid_from.replace(tzinfo=timezone.utc)
        if valid_to.tzinfo is None:
            valid_to = valid_to.replace(tzinfo=timezone.utc)
        
        # Check validity period
        if now < valid_from:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Offer '{code}' is not yet valid. Valid from {valid_from.strftime('%Y-%m-%d %H:%M:%S UTC')}"
            )
        
        if now > valid_to:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Offer '{code}' has expired on {valid_to.strftime('%Y-%m-%d %H:%M:%S UTC')}"
            )
        
        # Check usage limit
        if offer.usageLimit and offer.usedCount >= offer.usageLimit:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Offer '{code}' has reached its usage limit"
            )
        
        # Check user's previous usage of this offer
        user_usage_count = self.db.query(func.count(UserOfferUsage.id)).filter(
            UserOfferUsage.userId == user_id,
            UserOfferUsage.offerId == offer.id
        ).scalar()
        
        # For now, allow 1 use per user per offer
        # You can make this configurable per offer if needed
        if user_usage_count >= 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"You have already used offer '{code}'"
            )
        
        # Check minimum booking amount
        if booking_amount < offer.minBookingAmount:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Minimum booking amount of ₹{offer.minBookingAmount} required to use this offer"
            )
        
        return offer
    
    def calculate_discount(self, offer: Offer, booking_amount: Decimal) -> Decimal:
        """Calculate discount amount based on offer type"""
        if offer.discountType == DiscountTypeEnum.flat:
            discount = offer.discountValue
        else:  # percentage
            discount = (booking_amount * offer.discountValue) / Decimal('100')
        
        # Apply max discount cap if set
        if offer.maxDiscount and discount > offer.maxDiscount:
            discount = offer.maxDiscount
        
        # Discount cannot exceed booking amount
        if discount > booking_amount:
            discount = booking_amount
        
        return discount.quantize(Decimal('0.01'))
    
    def apply_offer(self, code: str, user_id: int, booking_id: str, booking_amount: Decimal):
        """
        Apply offer to a booking
        
        Returns discount amount and creates usage record
        """
        # Validate offer
        offer = self.validate_offer(code, user_id, booking_amount)
        
        # Calculate discount
        discount = self.calculate_discount(offer, booking_amount)
        
        # Create usage record
        usage = UserOfferUsage(
            userId=user_id,
            offerId=offer.id,
            bookingId=booking_id,
            discountApplied=discount
        )
        
        self.db.add(usage)
        
        # Increment offer used count
        offer.usedCount += 1
        
        self.db.commit()
        self.db.refresh(usage)
        
        return {
            "offer": offer,
            "discount_applied": float(discount),
            "original_amount": float(booking_amount),
            "final_amount": float(booking_amount - discount),
            "usage": usage
        }
    
    # ========== USER OFFER USAGE ==========
    
    def get_user_offer_usage(self, user_id: int, page: int = 1, page_size: int = 10):
        """Get user's offer usage history"""
        query = self.db.query(UserOfferUsage).filter(
            UserOfferUsage.userId == user_id
        ).order_by(UserOfferUsage.usedAt.desc())
        
        total = query.count()
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        offset = (page - 1) * page_size
        
        usage = query.offset(offset).limit(page_size).all()
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "usage": usage
        }
    
    def get_offer_usage_stats(self, offer_id: int, is_admin: bool = False):
        """Get usage statistics for an offer (admin only)"""
        if not is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can view offer statistics"
            )
        
        offer = self.get_offer_by_id(offer_id)
        
        total_usage = self.db.query(func.count(UserOfferUsage.id)).filter(
            UserOfferUsage.offerId == offer_id
        ).scalar()
        
        total_discount_given = self.db.query(func.sum(UserOfferUsage.discountApplied)).filter(
            UserOfferUsage.offerId == offer_id
        ).scalar() or Decimal('0')
        
        unique_users = self.db.query(func.count(func.distinct(UserOfferUsage.userId))).filter(
            UserOfferUsage.offerId == offer_id
        ).scalar()
        
        return {
            "offer": offer,
            "total_usage": total_usage,
            "total_discount_given": float(total_discount_given),
            "unique_users": unique_users,
            "usage_remaining": (offer.usageLimit - offer.usedCount) if offer.usageLimit else None
        }
    
    # ========== STATISTICS (ADMIN) ==========
    
    def get_offers_statistics(self, is_admin: bool = False):
        """Get overall offers statistics (admin only)"""
        if not is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can view statistics"
            )
        
        total_offers = self.db.query(func.count(Offer.id)).scalar()
        active_offers = self.db.query(func.count(Offer.id)).filter(Offer.isActive == True).scalar()
        
        total_usage = self.db.query(func.count(UserOfferUsage.id)).scalar()
        total_discount_given = self.db.query(func.sum(UserOfferUsage.discountApplied)).scalar() or Decimal('0')
        
        # Most used offers
        most_used = self.db.query(Offer).order_by(Offer.usedCount.desc()).limit(5).all()
        
        return {
            "total_offers": total_offers,
            "active_offers": active_offers,
            "total_usage": total_usage,
            "total_discount_given": float(total_discount_given),
            "most_used_offers": most_used
        }
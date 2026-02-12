from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from fastapi import HTTPException, status
from app.models.users import User, UserProfile, UserPreferences, UserStatusEnum, GenderEnum
from app.schemas.users import (
    UserUpdate, 
    UserProfileCreate, UserProfileUpdate,
    UserPreferencesCreate, UserPreferencesUpdate
)
from decimal import Decimal
from typing import Optional
import math


class UserService:
    def __init__(self, db: Session):
        self.db = db
    
    # ========== USER CRUD ==========
    
    def get_user_by_id(self, user_id: int):
        """Get user by ID"""
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with ID {user_id} not found"
            )
        return user
    
    def get_user_by_email(self, email: str):
        """Get user by email"""
        return self.db.query(User).filter(User.email == email).first()
    
    def update_user(self, user_id: int, data: UserUpdate, is_admin: bool = False):
        """Update user basic info"""
        user = self.get_user_by_id(user_id)
        
        update_data = data.model_dump(exclude_unset=True)
        
        # Update fullName if firstName or lastName changed
        if 'firstName' in update_data or 'lastName' in update_data:
            first_name = update_data.get('firstName', user.firstName)
            last_name = update_data.get('lastName', user.lastName)
            update_data['fullName'] = f"{first_name} {last_name}"
        
        # Only admins can change status
        if 'status' in update_data and not is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can change user status"
            )
        
        for field, value in update_data.items():
            setattr(user, field, value)
        
        self.db.commit()
        self.db.refresh(user)
        
        return user
    
    def delete_user(self, user_id: int):
        """Soft delete user (set status to inactive)"""
        user = self.get_user_by_id(user_id)
        
        user.status = UserStatusEnum.inactive
        
        self.db.commit()
        
        return {"message": f"User '{user.fullName}' deactivated successfully"}
    
    def list_users(
        self,
        page: int = 1,
        page_size: int = 10,
        status: Optional[UserStatusEnum] = None,
        search: Optional[str] = None
    ):
        """List users with filters and pagination (admin only)"""
        query = self.db.query(User)
        
        # Filter by status
        if status:
            query = query.filter(User.status == status)
        
        # Search by name, email, or phone
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    User.fullName.ilike(search_term),
                    User.email.ilike(search_term),
                    User.phone.ilike(search_term)
                )
            )
        
        # Sort by newest first
        query = query.order_by(User.createdAt.desc())
        
        # Pagination
        total = query.count()
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        offset = (page - 1) * page_size
        
        users = query.offset(offset).limit(page_size).all()
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "users": users
        }
    
    # ========== USER PROFILE ==========
    
    def create_profile(self, data: UserProfileCreate):
        """Create user profile"""
        # Verify user exists
        self.get_user_by_id(data.userId)
        
        # Check if profile already exists
        existing = self.db.query(UserProfile).filter(
            UserProfile.userId == data.userId
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Profile already exists for user ID {data.userId}"
            )
        
        profile = UserProfile(**data.model_dump())
        
        # Calculate profile completion percentage
        profile.profileCompletionPercent = self._calculate_profile_completion(profile)
        
        self.db.add(profile)
        self.db.commit()
        self.db.refresh(profile)
        
        return profile
    
    def get_profile(self, user_id: int):
        """Get user profile"""
        profile = self.db.query(UserProfile).filter(
            UserProfile.userId == user_id
        ).first()
        
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Profile not found for user ID {user_id}"
            )
        
        return profile
    
    def update_profile(self, user_id: int, data: UserProfileUpdate):
        """Update user profile"""
        profile = self.get_profile(user_id)
        
        update_data = data.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(profile, field, value)
        
        # Recalculate profile completion percentage
        profile.profileCompletionPercent = self._calculate_profile_completion(profile)
        
        self.db.commit()
        self.db.refresh(profile)
        
        return profile
    
    def _calculate_profile_completion(self, profile: UserProfile) -> Decimal:
        """Calculate profile completion percentage based on filled fields"""
        total_fields = 5
        filled_fields = 0
        
        if profile.dateOfBirth:
            filled_fields += 1
        if profile.gender:
            filled_fields += 1
        if profile.address:
            filled_fields += 1
        if profile.occupation:
            filled_fields += 1
        if profile.organization:
            filled_fields += 1
        
        percentage = (filled_fields / total_fields) * 100
        return Decimal(str(round(percentage, 2)))
    
    # ========== USER PREFERENCES ==========
    
    def create_preferences(self, data: UserPreferencesCreate):
        """Create user preferences"""
        # Verify user exists
        self.get_user_by_id(data.userId)
        
        # Check if preferences already exist
        existing = self.db.query(UserPreferences).filter(
            UserPreferences.userId == data.userId
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Preferences already exist for user ID {data.userId}"
            )
        
        preferences = UserPreferences(**data.model_dump())
        
        self.db.add(preferences)
        self.db.commit()
        self.db.refresh(preferences)
        
        return preferences
    
    def get_preferences(self, user_id: int):
        """Get user preferences"""
        preferences = self.db.query(UserPreferences).filter(
            UserPreferences.userId == user_id
        ).first()
        
        if not preferences:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Preferences not found for user ID {user_id}"
            )
        
        return preferences
    
    def update_preferences(self, user_id: int, data: UserPreferencesUpdate):
        """Update user preferences"""
        preferences = self.get_preferences(user_id)
        
        update_data = data.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(preferences, field, value)
        
        self.db.commit()
        self.db.refresh(preferences)
        
        return preferences
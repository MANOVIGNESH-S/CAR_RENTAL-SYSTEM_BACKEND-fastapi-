from fastapi import APIRouter, Depends, Query, HTTPException, status, Path
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.core.security import require_admin, require_user, get_current_account
from app.models.users import User, Admin, UserStatusEnum
from app.schemas.users import (
    UserUpdate, UserResponse, PaginatedUsersResponse,
    UserProfileCreate, UserProfileUpdate, UserProfileResponse,
    UserPreferencesCreate, UserPreferencesUpdate, UserPreferencesResponse
)
from app.services.user_service import UserService

router = APIRouter()


# ========== USER MANAGEMENT ==========

@router.get("/", response_model=PaginatedUsersResponse)
def list_users(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    status: Optional[UserStatusEnum] = Query(None, description="Filter by status"),
    search: Optional[str] = Query(None, description="Search by name, email, or phone"),
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: List all users with filters and pagination
    
    Filters:
    - status: active, inactive, suspended
    - search: Search by name, email, or phone
    """
    return UserService(db).list_users(
        page=page,
        page_size=page_size,
        status=status,
        search=search
    )


@router.get("/me", response_model=UserResponse)
def get_my_profile(
    user = Depends(require_user),
    db: Session = Depends(get_db)
):
    """
    User: Get my basic profile
    
    Shortcut for /users/{user_id} with automatic user_id detection.
    """
    return user


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int = Path(..., description="User ID "),
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Get user details
    
    - Users can only view their own profile
    - Admins can view any user profile
    """
    is_admin = isinstance(account, Admin)
    
    # Non-admin users can only view themselves
    if not is_admin and user_id != account.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own profile"
        )
    
    return UserService(db).get_user_by_id(user_id)


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int = Path(..., description="User ID "),
    data: UserUpdate = None,
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Update user information
    
    Users can update:
    - First name, last name, phone
    
    Admins can additionally update:
    - Account status
    """
    is_admin = isinstance(account, Admin)
    
    # Non-admin users can only update themselves
    if not is_admin and user_id != account.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own profile"
        )
    
    # Users cannot change their own status
    if not is_admin and data.status is not None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot change your own status"
        )
    
    return UserService(db).update_user(user_id, data, is_admin=is_admin)


@router.delete("/{user_id}")
def deactivate_user(
    user_id: int = Path(..., description="User ID "),
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Deactivate user account
    
    Sets account status to 'inactive'.
    """
    is_admin = isinstance(account, Admin)
    
    # Non-admin users can only deactivate themselves
    if not is_admin and user_id != account.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only deactivate your own account"
        )
    
    return UserService(db).delete_user(user_id)


# ========== USER PROFILE ==========

@router.post("/{user_id}/profile", response_model=UserProfileResponse, status_code=201)
def create_profile(
    user_id: int = Path(..., description="User ID "),
    data: UserProfileCreate = None,
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Create user profile
    
    Add detailed information:
    - Date of birth, gender
    - Address
    - Occupation, organization
    """
    is_admin = isinstance(account, Admin)
    
    # Non-admin users can only create their own profile
    if not is_admin and user_id != account.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only create your own profile"
        )
    
    data.userId = user_id
    return UserService(db).create_profile(data)


@router.get("/{user_id}/profile", response_model=UserProfileResponse)
def get_profile(
    user_id: int = Path(..., description="User ID "),
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Get user profile
    
    Includes profile completion percentage.
    """
    is_admin = isinstance(account, Admin)
    
    # Non-admin users can only view their own profile
    if not is_admin and user_id != account.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own profile"
        )
    
    return UserService(db).get_profile(user_id)


@router.put("/{user_id}/profile", response_model=UserProfileResponse)
def update_profile(
    user_id: int = Path(..., description="User ID "),
    data: UserProfileUpdate = None,
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Update user profile
    
    Profile completion percentage updates automatically.
    """
    is_admin = isinstance(account, Admin)
    
    # Non-admin users can only update their own profile
    if not is_admin and user_id != account.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own profile"
        )
    
    return UserService(db).update_profile(user_id, data)


# ========== USER PREFERENCES ==========

@router.post("/{user_id}/preferences", response_model=UserPreferencesResponse, status_code=201)
def create_preferences(
    user_id: int = Path(..., description="User ID "),
    data: UserPreferencesCreate = None,
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Create user preferences
    
    Configure:
    - Preferred address
    - Email/SMS notifications
    - Marketing emails
    """
    is_admin = isinstance(account, Admin)
    
    # Non-admin users can only create their own preferences
    if not is_admin and user_id != account.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only create your own preferences"
        )
    
    data.userId = user_id
    return UserService(db).create_preferences(data)


@router.get("/{user_id}/preferences", response_model=UserPreferencesResponse)
def get_preferences(
    user_id: int = Path(..., description="User ID "),
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Get user preferences
    """
    is_admin = isinstance(account, Admin)
    
    # Non-admin users can only view their own preferences
    if not is_admin and user_id != account.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own preferences"
        )
    
    return UserService(db).get_preferences(user_id)


@router.put("/{user_id}/preferences", response_model=UserPreferencesResponse)
def update_preferences(
    user_id: int = Path(..., description="User ID "),
    data: UserPreferencesUpdate = None,
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Update user preferences
    """
    is_admin = isinstance(account, Admin)
    
    # Non-admin users can only update their own preferences
    if not is_admin and user_id != account.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own preferences"
        )
    
    return UserService(db).update_preferences(user_id, data)
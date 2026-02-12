from fastapi import APIRouter, Depends, Query, HTTPException, status, Path
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.security import require_admin, require_user, get_current_account
from app.models.users import User, Admin
from app.schemas.documents import (
    UserDocumentsCreate, UserDocumentsUpdate, UserDocumentsResponse,
    AdditionalLicenseCreate, AdditionalLicenseUpdate, AdditionalLicenseResponse
)
from app.services.document_service import DocumentService

router = APIRouter()


# ========== USER DOCUMENTS ==========

@router.post("/{user_id}/documents", response_model=UserDocumentsResponse, status_code=201)
def create_documents(
    user_id: int = Path(..., description="User ID"),
    data: UserDocumentsCreate = None,
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Upload user documents
    
    Required documents:
    - Aadhar number (mandatory)
    - Driving license number + expiry (mandatory)
    - PAN number (optional)
    
    Documents require admin verification before booking.
    
    **Important:**
    - License expiry must be in the future
    - Only one document set per user
    """
    is_admin = isinstance(account, Admin)
    
    # Non-admin users can only create their own documents
    if not is_admin and user_id != account.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only upload your own documents"
        )
    
    data.userId = user_id
    return DocumentService(db).create_documents(data)


@router.get("/{user_id}/documents", response_model=UserDocumentsResponse)
def get_documents(
    user_id: int = Path(..., description="User ID"),
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Get user documents
    
    Shows:
    - Document numbers
    - Verification status for each document
    - License expiry date
    """
    is_admin = isinstance(account, Admin)
    
    # Non-admin users can only view their own documents
    if not is_admin and user_id != account.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own documents"
        )
    
    return DocumentService(db).get_documents(user_id)


@router.put("/{user_id}/documents", response_model=UserDocumentsResponse)
def update_documents(
    user_id: int = Path(..., description="User ID"),
    data: UserDocumentsUpdate = None,
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Update user documents
    
    Update document numbers or license expiry.
    
    **Important:**
    - If document numbers change, verification status resets
    - License expiry must be in the future
    """
    is_admin = isinstance(account, Admin)
    
    # Non-admin users can only update their own documents
    if not is_admin and user_id != account.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own documents"
        )
    
    return DocumentService(db).update_documents(user_id, data)


@router.patch("/{user_id}/documents/verify/{document_type}", response_model=UserDocumentsResponse)
def verify_document(
    user_id: int = Path(..., description="User ID"),
    document_type: str = Path(..., regex="^(license|aadhar|pan)$", description="Document type to verify"),
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Verify user document
    
    Document types:
    - **license**: Driving license verification
    - **aadhar**: Aadhar card verification
    - **pan**: PAN card verification
    
    Verification process:
    1. Check document authenticity
    2. Verify expiry date (for license)
    3. Mark as verified
    
    **Note:** Cannot verify expired licenses
    """
    return DocumentService(db).verify_document(user_id, document_type, is_admin=True)


@router.get("/{user_id}/documents/status")
def get_documents_verification_status(
    user_id: int = Path(..., description="User ID"),
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Get document verification status summary
    
    Returns:
    - Individual verification status for each document
    - Overall verification status
    - License expiry status
    """
    is_admin = isinstance(account, Admin)
    
    # Non-admin users can only view their own status
    if not is_admin and user_id != account.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own verification status"
        )
    
    return DocumentService(db).get_documents_verification_status(user_id)


# ========== ADDITIONAL LICENSES ==========

@router.post("/{user_id}/additional-licenses", response_model=AdditionalLicenseResponse, status_code=201)
def add_additional_license(
    user_id: int = Path(..., description="User ID"),
    data: AdditionalLicenseCreate = None,
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Add additional license (family/friend/colleague)
    
    Allows adding driving licenses of people authorized to drive your rental:
    - **Family members**
    - **Friends**
    - **Colleagues**
    
    Requirements:
    - Valid license number and expiry date
    - License must not be expired
    - Unique phone number for each license
    - Holder name and relationship type
    
    **Important:**
    - Requires admin verification before use in bookings
    - License holder must be present during vehicle pickup
    - Cannot add duplicate license+phone combinations
    """
    is_admin = isinstance(account, Admin)
    
    # Non-admin users can only add for themselves
    if not is_admin and user_id != account.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only add additional licenses for yourself"
        )
    
    data.userId = user_id
    return DocumentService(db).add_additional_license(data)


@router.get("/{user_id}/additional-licenses", response_model=List[AdditionalLicenseResponse])
def get_additional_licenses(
    user_id: int = Path(..., description="User ID"),
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Get all additional licenses for a user
    
    Shows verification status for each license.
    Sorted by newest first.
    """
    is_admin = isinstance(account, Admin)
    
    # Non-admin users can only view their own licenses
    if not is_admin and user_id != account.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own additional licenses"
        )
    
    return DocumentService(db).get_additional_licenses(user_id)


@router.get("/additional-licenses/{license_id}", response_model=AdditionalLicenseResponse)
def get_additional_license(
    license_id: int = Path(..., description="License ID"),
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Get specific additional license details
    """
    license_obj = DocumentService(db).get_additional_license_by_id(license_id)
    
    is_admin = isinstance(account, Admin)
    
    # Non-admin users can only view their own licenses
    if not is_admin and license_obj.userId != account.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own additional licenses"
        )
    
    return license_obj


@router.put("/additional-licenses/{license_id}", response_model=AdditionalLicenseResponse)
def update_additional_license(
    license_id: int = Path(..., description="License ID"),
    data: AdditionalLicenseUpdate = None,
    user = Depends(require_user),
    db: Session = Depends(get_db)
):
    """
    User: Update additional license
    
    Update:
    - License expiry date
    - Holder name
    - Relationship type
    - Phone number
    
    **Important:**
    - Changing license number or phone resets verification status
    - Requires re-verification by admin
    """
    return DocumentService(db).update_additional_license(license_id, data, user.id)


@router.delete("/additional-licenses/{license_id}")
def delete_additional_license(
    license_id: int = Path(..., description="License ID"),
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Delete additional license
    
    Removes the additional license from the account.
    Cannot be used in future bookings after deletion.
    """
    is_admin = isinstance(account, Admin)
    user_id = account.id if isinstance(account, User) else None
    
    return DocumentService(db).delete_additional_license(license_id, user_id, is_admin)


@router.patch("/additional-licenses/{license_id}/verify", response_model=AdditionalLicenseResponse)
def verify_additional_license(
    license_id: int = Path(..., description="License ID"),
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Verify additional license
    
    Verification checklist:
    1. Check license document authenticity
    2. Verify expiry date is valid (not expired)
    3. Confirm holder information is accurate
    4. Mark as verified
    
    After verification:
    - License can be assigned to bookings
    - Holder can drive rental vehicles
    
    **Note:** Cannot verify expired licenses
    """
    return DocumentService(db).verify_additional_license(license_id, is_admin=True)


@router.patch("/additional-licenses/{license_id}/unverify", response_model=AdditionalLicenseResponse)
def unverify_additional_license(
    license_id: int = Path(..., description="License ID"),
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Unverify additional license
    
    Removes verification status.
    Use when:
    - Document found to be invalid
    - License has been updated and needs re-verification
    - Suspicious activity detected
    """
    return DocumentService(db).unverify_additional_license(license_id, is_admin=True)
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.documents import UserDocuments, AdditionalLicense
from app.models.users import User
from app.schemas.documents import (
    UserDocumentsCreate, UserDocumentsUpdate,
    AdditionalLicenseCreate, AdditionalLicenseUpdate
)
from datetime import date
from typing import List


class DocumentService:
    def __init__(self, db: Session):
        self.db = db
    
    # ========== USER DOCUMENTS ==========
    
    def create_documents(self, data: UserDocumentsCreate):
        """Create user documents"""
        # Verify user exists
        user = self.db.query(User).filter(User.id == data.userId).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with ID {data.userId} not found"
            )
        
        # Check if documents already exist
        existing = self.db.query(UserDocuments).filter(
            UserDocuments.userId == data.userId
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Documents already exist for user ID {data.userId}"
            )
        
        # Validate license expiry
        if data.licenseExpiry < date.today():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="License expiry date must be in the future"
            )
        
        documents = UserDocuments(**data.model_dump())
        
        self.db.add(documents)
        self.db.commit()
        self.db.refresh(documents)
        
        return documents
    
    def get_documents(self, user_id: int):
        """Get user documents"""
        documents = self.db.query(UserDocuments).filter(
            UserDocuments.userId == user_id
        ).first()
        
        if not documents:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Documents not found for user ID {user_id}"
            )
        
        return documents
    
    def update_documents(self, user_id: int, data: UserDocumentsUpdate):
        """Update user documents"""
        documents = self.get_documents(user_id)
        
        update_data = data.model_dump(exclude_unset=True)
        
        # Validate license expiry if provided
        if 'licenseExpiry' in update_data and update_data['licenseExpiry'] < date.today():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="License expiry date must be in the future"
            )
        
        # Reset verification flags if document numbers change
        if 'aadharNumber' in update_data and update_data['aadharNumber'] != documents.aadharNumber:
            documents.aadharVerified = False
        
        if 'panNumber' in update_data and update_data['panNumber'] != documents.panNumber:
            documents.panVerified = False
        
        if 'licenseNumber' in update_data and update_data['licenseNumber'] != documents.licenseNumber:
            documents.licenseVerified = False
        
        for field, value in update_data.items():
            setattr(documents, field, value)
        
        self.db.commit()
        self.db.refresh(documents)
        
        return documents
    
    def verify_document(self, user_id: int, document_type: str, is_admin: bool = False):
        """Verify user document (admin only)"""
        if not is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can verify documents"
            )
        
        documents = self.get_documents(user_id)
        
        if document_type == "license":
            if documents.licenseExpiry < date.today():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Cannot verify expired license"
                )
            documents.licenseVerified = True
        elif document_type == "aadhar":
            documents.aadharVerified = True
        elif document_type == "pan":
            if not documents.panNumber:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="PAN number not provided"
                )
            documents.panVerified = True
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid document type: {document_type}. Must be 'license', 'aadhar', or 'pan'"
            )
        
        self.db.commit()
        self.db.refresh(documents)
        
        return documents
    
    def get_documents_verification_status(self, user_id: int):
        """Get document verification status summary"""
        documents = self.get_documents(user_id)
        
        return {
            "userId": user_id,
            "licenseVerified": documents.licenseVerified,
            "aadharVerified": documents.aadharVerified,
            "panVerified": documents.panVerified,
            "allVerified": documents.licenseVerified and documents.aadharVerified and (documents.panVerified if documents.panNumber else True),
            "licenseExpired": documents.licenseExpiry < date.today()
        }
    
    # ========== ADDITIONAL LICENSES ==========
    
    def add_additional_license(self, data: AdditionalLicenseCreate):
        """Add additional license (family/friend/colleague)"""
        # Verify user exists
        user = self.db.query(User).filter(User.id == data.userId).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with ID {data.userId} not found"
            )
        
        # Validate license expiry (already done in schema validator, but double-check)
        if data.licenseExpiry < date.today():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="License expiry date must be in the future"
            )
        
        # Check for duplicate (same license + phone combination)
        existing = self.db.query(AdditionalLicense).filter(
            AdditionalLicense.licenseNumber == data.licenseNumber,
            AdditionalLicense.phoneNumber == data.phoneNumber
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"License {data.licenseNumber} with phone {data.phoneNumber} already exists"
            )
        
        license_obj = AdditionalLicense(**data.model_dump())
        
        self.db.add(license_obj)
        self.db.commit()
        self.db.refresh(license_obj)
        
        return license_obj
    
    def get_additional_licenses(self, user_id: int) -> List[AdditionalLicense]:
        """Get all additional licenses for a user"""
        return self.db.query(AdditionalLicense).filter(
            AdditionalLicense.userId == user_id
        ).order_by(AdditionalLicense.addedDate.desc()).all()
    
    def get_additional_license_by_id(self, license_id: int):
        """Get additional license by ID"""
        license_obj = self.db.query(AdditionalLicense).filter(
            AdditionalLicense.id == license_id
        ).first()
        
        if not license_obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Additional license with ID {license_id} not found"
            )
        
        return license_obj
    
    def update_additional_license(self, license_id: int, data: AdditionalLicenseUpdate, user_id: int):
        """Update additional license"""
        license_obj = self.get_additional_license_by_id(license_id)
        
        # Verify ownership
        if license_obj.userId != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only update your own additional licenses"
            )
        
        update_data = data.model_dump(exclude_unset=True)
        
        # Validate license expiry if provided
        if 'licenseExpiry' in update_data and update_data['licenseExpiry'] < date.today():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="License expiry date must be in the future"
            )
        
        # Reset verification if critical fields change
        if 'licenseNumber' in update_data or 'phoneNumber' in update_data:
            license_obj.isVerified = False
        
        for field, value in update_data.items():
            setattr(license_obj, field, value)
        
        self.db.commit()
        self.db.refresh(license_obj)
        
        return license_obj
    
    def delete_additional_license(self, license_id: int, user_id: int, is_admin: bool = False):
        """Delete additional license"""
        license_obj = self.get_additional_license_by_id(license_id)
        
        # Verify ownership (users can only delete their own, admins can delete any)
        if not is_admin and license_obj.userId != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only delete your own additional licenses"
            )
        
        holder_name = license_obj.holderName
        
        self.db.delete(license_obj)
        self.db.commit()
        
        return {"message": f"Additional license for '{holder_name}' deleted successfully"}
    
    def verify_additional_license(self, license_id: int, is_admin: bool = False):
        """Verify additional license (admin only)"""
        if not is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can verify additional licenses"
            )
        
        license_obj = self.get_additional_license_by_id(license_id)
        
        # Check if license is expired
        if license_obj.licenseExpiry < date.today():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot verify expired license"
            )
        
        license_obj.isVerified = True
        
        self.db.commit()
        self.db.refresh(license_obj)
        
        return license_obj
    
    def unverify_additional_license(self, license_id: int, is_admin: bool = False):
        """Unverify additional license (admin only)"""
        if not is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can unverify licenses"
            )
        
        license_obj = self.get_additional_license_by_id(license_id)
        
        license_obj.isVerified = False
        
        self.db.commit()
        self.db.refresh(license_obj)
        
        return license_obj
from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, List
from datetime import datetime
from uuid import UUID
import re

class ForgotPasswordRequest(BaseModel):
    """Request password reset link"""
    email: EmailStr = Field(..., description="User's registered email")

class ResetPasswordRequest(BaseModel):
    """Reset password using token from email"""
    token: str = Field(..., min_length=32, description="Password reset token")
    newPassword: str = Field(..., min_length=8, max_length=100, description="New password")
    
    @field_validator('newPassword')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'[0-9]', v):
            raise ValueError('Password must contain at least one digit')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one special character')
        return v
    
class ChangePasswordRequest(BaseModel):
    """Change password within app (requires current password)"""
    currentPassword: str = Field(..., description="Current password for verification")
    newPassword: str = Field(..., min_length=8, max_length=100, description="New password")
    
    @field_validator('newPassword')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'[0-9]', v):
            raise ValueError('Password must contain at least one digit')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one special character')
        return v

class LoginRequest(BaseModel):
    identifier: str = Field(example="admin@gmail.com", description="Email or phone number")
    password: str = Field(min_length=8, example="Admin@123")
    
    @field_validator('identifier')
    def validate_identifier(cls, v):
        if not v:
            raise ValueError('Email or phone number is required')
        return v.strip()


class RegisterRequest(BaseModel):
    firstName: str = Field(max_length=50, example="Mano")
    lastName: str = Field(max_length=50, example="Vignesh")
    email: EmailStr = Field(example="mano@example.com")
    phone: str = Field(example="+919876543210", pattern=r'^\+?[0-9]{10,15}$')
    password: str = Field(example="SecurePass123", min_length=8)
    
    @field_validator('email')
    def validate_email(cls, v):
        return v.lower()


class TokenResponse(BaseModel):
    """
    OAuth2 token response with RBAC scopes
    
    **Note:** The example below shows JWT structure for documentation.
    Actual API responses contain valid, signed JWT tokens.
    
    Fields:
    - access_token: JWT access token (24 hours validity)
    - refresh_token: JWT refresh token (7 days validity)
    - token_type: Always "bearer" (OAuth2 spec)
    - expires_in: Token expiration in seconds
    - scopes: List of permission scopes assigned to user's role
    """
    access_token: str = Field(
        ...,
        description="JWT access token (valid for 24 hours)",
        examples=[
            "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZW1haWwiOiJ1c2VyQGV4YW1wbGUuY29tIiwiYWNjb3VudF90eXBlIjoidXNlciIsInNjb3BlcyI6WyJib29raW5nczpyZWFkIiwiYm9va2luZ3M6d3JpdGUiXSwiZXhwIjoxNzYyMTI1MDAwLCJqdGkiOiIxMjM0NTY3OC0xMjM0LTEyMzQtMTIzNC0xMjM0NTY3ODkwYWIifQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
        ]
    )
    token_type: str = Field(
        default="bearer",
        description="Token type (OAuth2 spec requires lowercase)",
        examples=["bearer"]
    )
    expires_in: int = Field(
        ...,
        description="Access token expiration time in seconds (86400 = 24 hours)",
        examples=[86400]
    )
    scopes: List[str] = Field(
        default=[],
        description="List of permission scopes assigned to the user based on their role",
        examples=[[
            "users:read",
            "users:update",
            "vehicles:read",
            "vehicles:search",
            "bookings:create",
            "bookings:read",
            "bookings:write",
            "bookings:cancel",
            "payments:create",
            "payments:read",
            "loyalty:read",
            "loyalty:redeem",
            "offers:read",
            "offers:apply",
            "reviews:create",
            "reviews:read"
        ]]
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZW1haWwiOiJ1c2VyQGV4YW1wbGUuY29tIiwiYWNjb3VudF90eXBlIjoidXNlciIsInNjb3BlcyI6WyJib29raW5nczpyZWFkIiwiYm9va2luZ3M6d3JpdGUiXSwiZXhwIjoxNzYyMTI1MDAwLCJqdGkiOiIxMjM0NTY3OC0xMjM0LTEyMzQtMTIzNC0xMjM0NTY3ODkwYWIifQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c",
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6Ijg3NjU0MzIxLTQzMjEtNDMyMS00MzIxLTA5ODc2NTQzMjFhYiIsImV4cCI6MTc2MjcyOTgwMH0.Kd7e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y",
                "token_type": "bearer",
                "expires_in": 86400,
                "scopes": [
                    "users:read",
                    "users:update",
                    "vehicles:read",
                    "vehicles:search",
                    "bookings:create",
                    "bookings:read",
                    "bookings:write",
                    "bookings:cancel",
                    "payments:create",
                    "payments:read",
                    "loyalty:read",
                    "loyalty:redeem",
                    "offers:read",
                    "offers:apply",
                    "reviews:create",
                    "reviews:read"
                ]
            }
        }


class RefreshTokenRequest(BaseModel):
    refreshToken: str = Field(
        ...,
        description="Refresh token from login or previous refresh",
        examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI5IiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6IjkxZGNmMDUxLWU2ZDUtNDNiZS04NmIyLTFhZDkxMmRkNzUzYyIsImV4cCI6MTc2MjY2ODI3MH0.imeRCfcHduDqdGsLe3WCYEWnWR2TaCT8bPX_Ant45EM"]
    )


class LogoutRequest(BaseModel):
    refreshToken: str = Field(
        ...,
        description="Refresh token to revoke",
        examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI5IiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6IjkxZGNmMDUxLWU2ZDUtNDNiZS04NmIyLTFhZDkxMmRkNzUzYyIsImV4cCI6MTc2MjY2ODI3MH0.imeRCfcHduDqdGsLe3WCYEWnWR2TaCT8bPX_Ant45EM"]
    )


class TokenData(BaseModel):
    user_id: int
    email: str
    account_type: str


class RefreshTokenBase(BaseModel):
    accountId: int
    accountType: str
    token: str
    jti: UUID
    expiresAt: datetime
    ipAddress: Optional[str] = Field(None, max_length=45)
    userAgent: Optional[str] = None


class RefreshTokenCreate(RefreshTokenBase):
    pass


class RefreshTokenResponse(RefreshTokenBase):
    id: int
    createdAt: datetime
    revoked: bool
    revokedAt: Optional[datetime] = None
    replacedBy: Optional[UUID] = None

    class Config:
        from_attributes = True


class TokenRevocationBase(BaseModel):
    jti: UUID
    accountId: int
    accountType: str
    reason: Optional[str] = Field(None, max_length=255)
    expiresAt: datetime


class TokenRevocationCreate(TokenRevocationBase):
    pass


class TokenRevocationResponse(TokenRevocationBase):
    id: int
    revokedAt: datetime

    class Config:
        from_attributes = True
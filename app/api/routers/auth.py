from fastapi import APIRouter, Depends, Request, Query, Response, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.core.security import get_current_account, require_user, require_admin
from app.core.config import settings
from app.services.auth_service import AuthService

from app.schemas.auth import (
    TokenResponse,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    ChangePasswordRequest
)
from app.schemas.users import UserCreate, UserResponse, AdminResponse

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
def login(
    response: Response,
    request: Request,
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    token_data = AuthService(db).login(
        form.username,
        form.password,
        request
    )

    response.set_cookie(
        key="refresh_token",
        value=token_data["refresh_token"],
        httponly=True,
        secure=settings.ENVIRONMENT == "production",
        samesite="lax",
        max_age=7 * 24 * 60 * 60,
        path="/"
    )

    return {
        "access_token": token_data["access_token"],
        "token_type": token_data["token_type"],
        "expires_in": token_data["expires_in"],
        "scopes": token_data["scopes"],
        "refresh_token": ""
    }


@router.post("/register")
def register(
    response: Response,
    data: UserCreate,
    referral_code: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    result = AuthService(db).register_user(data, referral_code)

    if isinstance(result, dict) and "refresh_token" in result:
        response.set_cookie(
            key="refresh_token",
            value=result["refresh_token"],
            httponly=True,
            secure=settings.ENVIRONMENT == "production",
            samesite="lax",
            max_age=7 * 24 * 60 * 60,
            path="/"
        )
        result.pop("refresh_token")

    return result


@router.post("/refresh", response_model=TokenResponse)
def refresh(
    response: Response,
    request: Request,
    db: Session = Depends(get_db)
):
    refresh_token = request.cookies.get("refresh_token")

    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token not found. Please login again."
        )

    token_data = AuthService(db).refresh_tokens(
        refresh_token,
        request
    )

    response.set_cookie(
        key="refresh_token",
        value=token_data["refresh_token"],
        httponly=True,
        secure=settings.ENVIRONMENT == "production",
        samesite="lax",
        max_age=7 * 24 * 60 * 60,
        path="/"
    )

    return {
        "access_token": token_data["access_token"],
        "token_type": token_data["token_type"],
        "expires_in": token_data["expires_in"],
        "scopes": token_data["scopes"],
        "refresh_token": ""
    }


@router.post("/logout")
def logout(
    response: Response,
    request: Request,
    db: Session = Depends(get_db)
):
    refresh_token = request.cookies.get("refresh_token")

    if refresh_token:
        AuthService(db).logout(refresh_token)

    response.delete_cookie(
        key="refresh_token",
        path="/",
        samesite="lax"
    )

    return {"message": "Logged out successfully"}


@router.get("/me", response_model=UserResponse)
def get_me(
    account = Depends(require_user)
):
    return account

@router.get("/admin/me", response_model=AdminResponse)
def get_admin_me(
    account = Depends(require_admin)
):
    return account

@router.post("/forgot-password", status_code=200)
def forgot_password(
    data: ForgotPasswordRequest,
    db: Session = Depends(get_db)
):
    return AuthService(db).forgot_password(data.email)


@router.post("/reset-password", status_code=200)
def reset_password(
    data: ResetPasswordRequest,
    db: Session = Depends(get_db)
):
    return AuthService(db).reset_password(
        token=data.token,
        new_password=data.newPassword
    )


@router.post("/change-password", status_code=200)
def change_password(
    data: ChangePasswordRequest,
    current_user = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    return AuthService(db).change_password(
        user_id=current_user.id,
        current_password=data.currentPassword,
        new_password=data.newPassword
    )

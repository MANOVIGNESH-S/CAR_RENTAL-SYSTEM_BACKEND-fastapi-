from datetime import datetime, timedelta, timezone
import uuid
from jose import JWTError, jwt, ExpiredSignatureError
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import Depends, HTTPException, status, Security
from fastapi.security import OAuth2PasswordBearer, SecurityScopes
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.models.users import User, Admin
from app.models.auth import RefreshToken, AccountTypeEnum, Role, Permission, RolePermission
from typing import List, Optional


ph = PasswordHasher()

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login",
    scopes={
        "bookings:read": "Read booking information",
        "bookings:write": "Create and update bookings",
        "bookings:delete": "Delete bookings",
        "bookings:manage": "Full booking management",
        "payments:read": "Read payment information",
        "payments:write": "Process payments",
        "payments:refund": "Process refunds",
        "vehicles:read": "Read vehicle information",
        "vehicles:write": "Manage vehicles",
        "users:read": "Read user information",
        "users:write": "Manage users",
    }
)


def utc_now():
    """
    Get current UTC time as timezone-aware datetime

    """
    return datetime.now(timezone.utc)


def verify_password(plain: str, hashed: str) -> bool:
    try:
        ph.verify(hashed, plain)
        return True
    except VerifyMismatchError:
        return False


def get_password_hash(password: str) -> str:
    return ph.hash(password)


def get_user_permissions(user_id: int, account_type: str, db: Session) -> List[str]:
    """
    Get list of permission scopes for a user based on their role
    
    Returns list of permission names like:
    ['bookings:read', 'bookings:write', 'vehicles:read']
    """
    try:
        # Get user's role
        if account_type == "admin":
            account = db.query(Admin).filter(Admin.id == user_id).first()
        else:
            account = db.query(User).filter(User.id == user_id).first()
        
        if not account or not account.roleId:
            return []
        
        # Get permissions for this role
        permissions = db.query(Permission.permissionName).join(
            RolePermission, RolePermission.permissionId == Permission.id
        ).filter(
            RolePermission.roleId == account.roleId
        ).all()
        
        # Extract permission names
        scopes = [p.permissionName for p in permissions]
        
        # Add admin:all for superadmin role
        role = db.query(Role).filter(Role.id == account.roleId).first()
        if role and role.roleName == "superadmin":
            scopes.append("admin:all")
        
        return scopes
    
    except Exception as e:
        print(f"Error getting user permissions: {e}")
        return []


def create_access_token(data: dict, db: Session = None) -> tuple[str, uuid.UUID]:
    """
    Create JWT access token with user's permissions as scopes
    
    Args:
        data: Token payload (sub, email, account_type)
        db: Database session to fetch permissions
    
    Returns:
        (token, jti)
    """
    jti = uuid.uuid4()
    expire = utc_now() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    user_id = int(data.get("sub"))
    account_type = data.get("account_type")
    
    # Get user's permissions from database
    scopes = []
    if db:
        scopes = get_user_permissions(user_id, account_type, db)
    
    payload = {
        "sub": str(user_id),
        "email": data.get("email"),
        "account_type": account_type,
        "scopes": scopes,
        "exp": int(expire.timestamp()),
        "jti": str(jti)
    }
    
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return token, jti


def create_refresh_token(account_id: int, account_type: str, ip: str, ua: str, db: Session) -> str:
    """Create refresh token (no scopes needed)"""
    jti = uuid.uuid4()
    expire = utc_now() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    
    payload = {
        "sub": str(account_id),
        "account_type": account_type,
        "jti": str(jti),
        "exp": int(expire.timestamp())
    }
    
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    
    db.add(RefreshToken(
        accountId=account_id,
        accountType=AccountTypeEnum(account_type),
        token=token,
        jti=jti,
        expiresAt=expire,
        ipAddress=ip,
        userAgent=ua,
        revoked=False
    ))
    db.commit()
    
    return token


def decode_token(token: str) -> dict:
    """Decode and validate JWT token"""
    try:
        payload = jwt.decode(
            token, 
            settings.SECRET_KEY, 
            algorithms=[settings.ALGORITHM],
            options={"verify_exp": True}
        )
        return payload
    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token validation failed: {str(e)}"
        )


async def get_current_account(
    security_scopes: SecurityScopes,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    """
    Get current account with optional scope validation
    
    Usage:
        @router.get("/bookings/", dependencies=[Security(get_current_account, scopes=["bookings:read"])])
    """
    if security_scopes.scopes:
        authenticate_value = f'Bearer scope="{security_scopes.scope_str}"'
    else:
        authenticate_value = "Bearer"
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": authenticate_value},
    )
    
    try:
        payload = decode_token(token)
        
        account_id_str = payload.get("sub")
        account_type = payload.get("account_type")
        token_scopes = payload.get("scopes", [])
        
        if not account_id_str or not account_type:
            raise credentials_exception
        
        # Verify required scopes
        if security_scopes.scopes:
            # Check if user has admin:all (bypass)
            if "admin:all" not in token_scopes:
                # Check each required scope
                for scope in security_scopes.scopes:
                    if scope not in token_scopes:
                        raise HTTPException(
                            status_code=status.HTTP_403_FORBIDDEN,
                            detail=f"Not enough permissions. Required scope: {scope}",
                            headers={"WWW-Authenticate": authenticate_value},
                        )
        
        account_id = int(account_id_str)
        
    except (JWTError, ValueError):
        raise credentials_exception
    
    # Get account from database
    if account_type == "admin":
        account = db.query(Admin).filter(Admin.id == account_id).first()
    elif account_type == "user":
        account = db.query(User).filter(User.id == account_id).first()
    else:
        raise credentials_exception
    
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    if account.status.value != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is suspended or inactive"
        )
    
    return account


async def require_admin(account = Security(get_current_account, scopes=[])):
    """Require admin account type"""
    if not isinstance(account, Admin):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return account


async def require_user(account = Security(get_current_account, scopes=[])):
    """Require user account type"""
    if not isinstance(account, User):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User access required"
        )
    return account


def verify_refresh_token(token: str, db: Session) -> RefreshToken:
    """
    Verify refresh token and return RefreshToken object
    """
    payload = decode_token(token)
    jti_str = payload.get("jti")
    
    if not jti_str:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    try:
        jti = uuid.UUID(jti_str)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token ID format"
        )
    
    rt = db.query(RefreshToken).filter(
        RefreshToken.jti == jti,
        RefreshToken.revoked == False
    ).first()
    
    if not rt:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token not found or revoked"
        )
    
    current_time = utc_now()
    
    # Handle both timezone-aware and timezone-naive expiresAt
    if rt.expiresAt.tzinfo is None:
        # Database returned naive datetime, make it UTC-aware
        expires_at = rt.expiresAt.replace(tzinfo=timezone.utc)
    else:
        expires_at = rt.expiresAt
    
    if expires_at < current_time:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token expired"
        )
    
    return rt


def revoke_refresh_token(rt: RefreshToken, db: Session):
    """Revoke a refresh token"""
    rt.revoked = True
    rt.revokedAt = utc_now()
    db.commit()


def revoke_all_user_tokens(account_id: int, account_type: str, db: Session):
    """Revoke all refresh tokens for a user"""
    db.query(RefreshToken).filter(
        RefreshToken.accountId == account_id,
        RefreshToken.accountType == AccountTypeEnum(account_type),
        RefreshToken.revoked == False
    ).update({
        "revoked": True,
        "revokedAt": utc_now()
    })
    db.commit()


def get_client_info(request) -> tuple[str, str]:
    """Get client IP and user agent"""
    return (
        request.client.host if request.client else "unknown",
        request.headers.get("user-agent", "unknown")
    )


async def verify_websocket_token(token: str):
    """Verify JWT token for WebSocket connections"""
    from app.core.database import SessionLocal
    
    db = None
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = int(payload.get("sub"))
        account_type = payload.get("account_type")
        
        if not user_id:
            raise Exception("Invalid token")
        
        db = SessionLocal()
        
        if account_type == "user":
            user = db.query(User).filter(User.id == user_id).first()
        elif account_type == "admin":
            user = db.query(Admin).filter(Admin.id == user_id).first()
        else:
            raise Exception("Invalid account type")
        
        if not user:
            raise Exception("User not found")
        
        print(f"WebSocket token verified for user {user_id}")
        return user
    
    except JWTError as e:
        raise Exception(f"Invalid token: {str(e)}")
    except Exception as e:
        raise Exception(str(e))
    finally:
        if db:
            db.close()


# Convenience functions for common scope checks
async def require_booking_read(account = Security(get_current_account, scopes=["bookings:read"])):
    """Require bookings:read permission"""
    return account


async def require_booking_write(account = Security(get_current_account, scopes=["bookings:write"])):
    """Require bookings:write permission"""
    return account


async def require_booking_manage(account = Security(get_current_account, scopes=["bookings:manage"])):
    """Require bookings:manage permission"""
    return account
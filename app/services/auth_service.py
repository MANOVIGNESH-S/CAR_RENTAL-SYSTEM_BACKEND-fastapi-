from sqlalchemy.orm import Session
from fastapi import HTTPException, Request, status
from app.models.users import User, Admin
from app.models.auth import Role
from app.schemas.users import UserCreate
from app.core.security import (
    verify_password, get_password_hash, create_access_token,
    create_refresh_token, verify_refresh_token, revoke_refresh_token,
    revoke_all_user_tokens, get_client_info, get_user_permissions,
    utc_now  
)
from app.core.config import settings
from datetime import datetime
from typing import Optional
import secrets
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta


# Format: {token: {"email": "user@example.com", "expiry": datetime}}
password_reset_tokens = {}

class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def login(self, identifier: str, password: str, request: Request):
        """Login service supporting both Users and Admins"""
        account = None
        account_type = None

        # Identify account by email or phone
        if '@' in identifier:
            account = self.db.query(User).filter(User.email == identifier.lower()).first()
            if account:
                account_type = "user"
            else:
                account = self.db.query(Admin).filter(Admin.email == identifier.lower()).first()
                if account:
                    account_type = "admin"
        else:
            account = self.db.query(User).filter(User.phone == identifier).first()
            if account:
                account_type = "user"
            else:
                account = self.db.query(Admin).filter(Admin.phone == identifier).first()
                if account:
                    account_type = "admin"

        # Authentication checks
        if not account:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

        if not verify_password(password, account.password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

        if account.status.value != "active":
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is inactive")

        account.lastLoginAt = utc_now()
        self.db.commit()

        # Client info
        ip, ua = get_client_info(request)

        # Generate tokens
        access_token, _ = create_access_token(
            data={
                "sub": str(account.id),
                "email": account.email,
                "account_type": account_type
            },
            db=self.db
        )

        refresh_token = create_refresh_token(
            account_id=account.id,
            account_type=account_type,
            ip=ip,
            ua=ua,
            db=self.db
        )

        # Fetch RBAC scopes
        scopes = get_user_permissions(account.id, account_type, self.db)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "scopes": scopes
        }
    
    def register_user(self, data: UserCreate, referral_code: Optional[str] = None):
        """Register new user with optional referral code"""
        # Check if email exists
        if self.db.query(User).filter(User.email == data.email.lower()).first():
            raise HTTPException(status_code=409, detail="Email already registered")
        
        # Check if phone exists
        if self.db.query(User).filter(User.phone == data.phone).first():
            raise HTTPException(status_code=409, detail="Phone already registered")
        
        # Get user role
        role = self.db.query(Role).filter(Role.roleName == "user").first()
        if not role:
            raise HTTPException(
                status_code=500,
                detail="User role not configured. Run: python scripts/init_rbac.py"
            )
        
        # Create user
        user = User(
            roleId=role.id,
            firstName=data.firstName,
            lastName=data.lastName,
            fullName=f"{data.firstName} {data.lastName}",
            email=data.email.lower(),
            phone=data.phone,
            password=get_password_hash(data.password),
            status="active",
            registrationSource=data.registrationSource
        )
        
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        
        # LOYALTY & REFERRAL INTEGRATION
        try:
            from app.services.loyalty_service import LoyaltyService
            from app.schemas.loyalty import LoyaltyAccountCreate
            
            loyalty_service = LoyaltyService(self.db)
            
            loyalty_account = loyalty_service.create_loyalty_account(
                LoyaltyAccountCreate(userId=user.id, referralCode="")
            )
            
            if referral_code:
                try:
                    referrer_account = loyalty_service.get_loyalty_account_by_referral_code(referral_code)
                    
                    from app.models.loyalty import Referral, ReferralStatusEnum
                    referral = Referral(
                        referrerId=referrer_account.userId,
                        refereeEmail=user.email,
                        referralCode=referral_code,
                        signupDate=utc_now(),  
                        status=ReferralStatusEnum.pending,
                        pointsEarned=0
                    )
                    self.db.add(referral)
                    self.db.commit()
                    
                    print(f"Referral created: {referrer_account.userId} → {user.email}")
                    
                except HTTPException as e:
                    print(f"Invalid referral code: {referral_code}")
                except Exception as e:
                    print(f"Error processing referral: {e}")
            
            print(f"Loyalty account created for user {user.id}: {loyalty_account.referralCode}")
            
        except Exception as e:
            print(f"Error creating loyalty account: {e}")
        
        return {
            "message": "User registered successfully",
            "userId": user.id,
            "email": user.email
        }
    
    def refresh_tokens(self, token: str, request: Request):
        """Refresh access token"""
        rt = verify_refresh_token(token, self.db)
        
        ip, ua = get_client_info(request)
        
        # Get user's scopes for new token
        scopes = get_user_permissions(rt.accountId, rt.accountType.value, self.db)
        
        # Get user email
        if rt.accountType.value == "admin":
            account = self.db.query(Admin).filter(Admin.id == rt.accountId).first()
        else:
            account = self.db.query(User).filter(User.id == rt.accountId).first()
        
        new_access, _ = create_access_token(
            data={
                "sub": str(rt.accountId),
                "email": account.email if account else "",
                "account_type": rt.accountType.value
            },
            db=self.db
        )
        
        new_refresh = create_refresh_token(rt.accountId, rt.accountType.value, ip, ua, self.db)
        
        revoke_refresh_token(rt, self.db)
        
        return {
            "access_token": new_access,
            "refresh_token": new_refresh,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "scopes": scopes  
        }
    
    def logout(self, token: str):
        """Logout user"""
        rt = verify_refresh_token(token, self.db)
        revoke_refresh_token(rt, self.db)
        return {"message": "Logged out successfully"}
    
    def logout_all(self, account_id: int, account_type: str):
        """Logout from all devices"""
        revoke_all_user_tokens(account_id, account_type, self.db)
        return {"message": "Logged out from all devices"}
    
    def forgot_password(self, email: str):
        """Send password reset link to user's email"""
        
        # Find user by email
        user = self.db.query(User).filter(User.email == email).first()
        
        if not user:
            # Security: Don't reveal if email exists
            return {
                "message": "If the email exists, a password reset link has been sent."
            }
        
        # Generate secure token
        reset_token = secrets.token_urlsafe(32)
        
        # Store token in memory with expiry (15 minutes)
        expiry = datetime.utcnow() + timedelta(minutes=15)
        password_reset_tokens[reset_token] = {
            "email": email,
            "expiry": expiry
        }
        
        # Send email
        try:
            self._send_reset_email(user.email, user.fullName, reset_token)
        except Exception as e:
            print(f"Error sending reset email: {e}")
        
        return {
            "message": "If the email exists, a password reset link has been sent.",
            "email": email
        }
    
    def reset_password(self, token: str, new_password: str):
        """Reset password using email token"""
        
        # Check if token exists
        if token not in password_reset_tokens:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired reset token"
            )
        
        token_data = password_reset_tokens[token]
        
        # Check if token expired
        if token_data["expiry"] < datetime.utcnow():
            # Remove expired token
            del password_reset_tokens[token]
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Reset token has expired. Please request a new one."
            )
        
        # Get user by email
        user = self.db.query(User).filter(
            User.email == token_data["email"]
        ).first()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # DIRECTLY UPDATE PASSWORD
        user.password = get_password_hash(new_password)
        
        self.db.commit()
        
        # Remove used token
        del password_reset_tokens[token]
        
        return {
            "message": "Password reset successfully. You can now login with your new password.",
            "email": user.email
        }
    
      
    def change_password(self, user_id: int, current_password: str, new_password: str):
        """Change password within app"""
        
        # Get user
        user = self.db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Verify current password
        if not verify_password(current_password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Current password is incorrect"
            )
        
        # Check if new password is same as current
        if verify_password(new_password, user.password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="New password must be different from current password"
            )
        
        # DIRECTLY UPDATE PASSWORD
        user.password = get_password_hash(new_password)
        
        self.db.commit()
        
        return {
            "message": "Password changed successfully",
            "email": user.email
        }
    
    
    def _send_reset_email(self, to_email: str, user_name: str, reset_token: str):
        """Send password reset email"""
        
        # Create reset link
        reset_link = f"{settings.FRONTEND_URL}/reset-password?token={reset_token}"
        
        subject = f"{settings.APP_NAME} - Password Reset Request"
        
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: #007bff; color: white; padding: 20px; text-align: center; }}
                .content {{ background: #f9f9f9; padding: 30px; }}
                .button {{ 
                    display: inline-block; 
                    padding: 12px 30px; 
                    background: #007bff; 
                    color: white; 
                    text-decoration: none; 
                    border-radius: 5px;
                    margin: 20px 0;
                }}
                .footer {{ text-align: center; color: #666; font-size: 12px; margin-top: 30px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Password Reset Request</h1>
                </div>
                <div class="content">
                    <p>Hi {user_name},</p>
                    
                    <p>We received a request to reset your password.</p>
                    
                    <p>Click the button below to reset your password:</p>
                    
                    <a href="{reset_link}" class="button">Reset Password</a>
                    
                    <p>Or copy this link:</p>
                    <p style="word-break: break-all; color: #007bff;">{reset_link}</p>
                    
                    <p><strong>This link expires in 15 minutes.</strong></p>
                    
                    <p>If you didn't request this, ignore this email.</p>
                    
                    <p>Best regards,<br>{settings.APP_NAME} Team</p>
                </div>
                <div class="footer">
                    <p>&copy; 2025 {settings.APP_NAME}</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = settings.SMTP_FROM
        message["To"] = to_email
        
        html_part = MIMEText(html_body, "html")
        message.attach(html_part)
        
        try:
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                server.starttls()
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.sendmail(settings.SMTP_FROM, to_email, message.as_string())
                
            print(f"Reset email sent to {to_email}")
            
        except Exception as e:
            print(f"Failed to send email: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to send reset email: {str(e)}"
            )
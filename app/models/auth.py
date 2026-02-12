from sqlalchemy import Column, Integer, String, Boolean, Text, TIMESTAMP, ForeignKey, Index, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import uuid
import enum


class AccountTypeEnum(enum.Enum):
    user = "user"
    admin = "admin"


class Role(Base):
    __tablename__ = "roles"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    roleName = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    createdByAdminId = Column(Integer, ForeignKey("admins.id", ondelete="SET NULL"), nullable=True, index=True)
    isSystemRole = Column(Boolean, default=False, nullable=False, index=True)
    createdAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    
    users = relationship("User", back_populates="role")
    admins = relationship("Admin", foreign_keys="[Admin.roleId]", back_populates="role")
    role_permissions = relationship("RolePermission", back_populates="role", cascade="all, delete-orphan")
    created_by_admin = relationship("Admin", foreign_keys=[createdByAdminId], back_populates="created_roles")


class Permission(Base):
    __tablename__ = "permissions"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    permissionName = Column(String(100), unique=True, nullable=False, index=True)
    module = Column(String(50), nullable=True, index=True)
    description = Column(Text, nullable=True)
    createdAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    
    role_permissions = relationship("RolePermission", back_populates="permission", cascade="all, delete-orphan")


class RolePermission(Base):
    __tablename__ = "role_permissions"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    roleId = Column(Integer, ForeignKey("roles.id", ondelete="CASCADE"), nullable=False, index=True)
    permissionId = Column(Integer, ForeignKey("permissions.id", ondelete="CASCADE"), nullable=False, index=True)
    createdByAdminId = Column(Integer, ForeignKey("admins.id", ondelete="SET NULL"), nullable=True, index=True)
    createdAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    
    __table_args__ = (
        Index('idx_role_permissions_role_perm', 'roleId', 'permissionId', unique=True),
    )
    
    role = relationship("Role", back_populates="role_permissions")
    permission = relationship("Permission", back_populates="role_permissions")
    created_by_admin = relationship("Admin", foreign_keys=[createdByAdminId])


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    accountId = Column(Integer, nullable=False, index=True)
    accountType = Column(Enum(AccountTypeEnum), nullable=False, index=True)
    token = Column(Text, unique=True, nullable=False)
    jti = Column(UUID(as_uuid=True), unique=True, nullable=False, default=uuid.uuid4, index=True)
    expiresAt = Column(TIMESTAMP(timezone=True), nullable=False, index=True)
    createdAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    revoked = Column(Boolean, default=False, nullable=False, index=True)
    revokedAt = Column(TIMESTAMP(timezone=True), nullable=True)
    replacedBy = Column(UUID(as_uuid=True), nullable=True)
    ipAddress = Column(String(45), nullable=True)
    userAgent = Column(Text, nullable=True)
    
    __table_args__ = (
        Index('idx_refresh_tokens_account', 'accountId', 'accountType'),
    )


class TokenRevocation(Base):
    __tablename__ = "token_revocation"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    jti = Column(UUID(as_uuid=True), unique=True, nullable=False, index=True)
    accountId = Column(Integer, nullable=False, index=True)
    accountType = Column(Enum(AccountTypeEnum), nullable=False, index=True)
    reason = Column(String(255), nullable=True)
    revokedAt = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    expiresAt = Column(TIMESTAMP(timezone=True), nullable=False, index=True)
    
    __table_args__ = (
        Index('idx_token_revocation_account', 'accountId', 'accountType'),
    )
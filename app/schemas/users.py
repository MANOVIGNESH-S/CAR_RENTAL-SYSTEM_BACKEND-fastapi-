from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime, date
from enum import Enum
from typing import List


class RoleNameEnum(str, Enum):
    superadmin = "superadmin"
    sales_manager = "sales_manager"
    admin = "admin"
    user = "user"
    manager = "manager"


class UserStatusEnum(str, Enum):
    active = "active"
    inactive = "inactive"
    suspended = "suspended"


class AdminStatusEnum(str, Enum):
    active = "active"
    suspended = "suspended"

class RegistrationSourceEnum(str, Enum):
    web = "web"
    mobile = "mobile"


class GenderEnum(str, Enum):
    male = "male"
    female = "female"
    other = "other"


class AdminStatusEnum(str, Enum):
    active = "active"
    suspended = "suspended"


class RoleBase(BaseModel):
    roleName: str = Field(max_length=50)
    description: Optional[str] = None
    isSystemRole: bool = False


class RoleCreate(RoleBase):
    createdByAdminId: Optional[int] = None


class RoleUpdate(BaseModel):
    roleName: Optional[str] = Field(None, max_length=50)
    description: Optional[str] = None


class RoleResponse(RoleBase):
    id: int
    createdByAdminId: Optional[int] = None
    createdAt: datetime
    updatedAt: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserBase(BaseModel):
    firstName: str = Field(max_length=50)
    lastName: str = Field(max_length=50)
    email: EmailStr
    phone: str = Field(max_length=15)


class UserCreate(UserBase):
    password: str = Field(min_length=8)
    roleId: int = Field(default=2)
    registrationSource: RegistrationSourceEnum = RegistrationSourceEnum.web


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    firstName: Optional[str] = Field(None, max_length=50)
    lastName: Optional[str] = Field(None, max_length=50)
    phone: Optional[str] = Field(None, max_length=15)
    status: Optional[UserStatusEnum] = None


class UserResponse(UserBase):
    id: int
    roleId: int
    fullName: str
    status: UserStatusEnum
    isEmailVerified: bool
    isPhoneVerified: bool
    registrationSource: RegistrationSourceEnum
    createdAt: datetime
    updatedAt: Optional[datetime] = None
    lastLoginAt: Optional[datetime] = None

    class Config:
        from_attributes = True

class AdminResponse(BaseModel):
    id: int
    roleId: int
    adminName: str
    email: str
    phone: str
    status: AdminStatusEnum
    createdAt: datetime
    updatedAt: Optional[datetime] = None
    lastLoginAt: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserProfileBase(BaseModel):
    dateOfBirth: Optional[date] = None
    gender: Optional[GenderEnum] = None
    address: Optional[str] = None
    occupation: Optional[str] = Field(None, max_length=100)
    organization: Optional[str] = Field(None, max_length=100)


class UserProfileCreate(UserProfileBase):
    userId: int


class UserProfileUpdate(UserProfileBase):
    pass


class UserProfileResponse(UserProfileBase):
    id: int
    userId: int
    profileCompletionPercent: float
    createdAt: datetime
    updatedAt: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserPreferencesBase(BaseModel):
    preferredAddress: Optional[str] = None
    emailNotifications: bool = True
    smsNotifications: bool = True
    marketingEmails: bool = False


class UserPreferencesCreate(UserPreferencesBase):
    userId: int


class UserPreferencesUpdate(UserPreferencesBase):
    pass


class UserPreferencesResponse(UserPreferencesBase):
    id: int
    userId: int
    createdAt: datetime
    updatedAt: Optional[datetime] = None

    class Config:
        from_attributes = True


class AdminBase(BaseModel):
    adminName: str = Field(max_length=100)
    email: EmailStr
    phone: str = Field(max_length=15)


class AdminCreate(AdminBase):
    password: str = Field(min_length=8)
    roleId: int


class AdminLogin(BaseModel):
    email: EmailStr
    password: str


class AdminUpdate(BaseModel):
    adminName: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=15)
    status: Optional[AdminStatusEnum] = None


class AdminResponse(AdminBase):
    id: int
    roleId: int
    status: AdminStatusEnum
    lastLoginAt: Optional[datetime] = None
    createdAt: datetime
    updatedAt: Optional[datetime] = None

    class Config:
        from_attributes = True

class PaginatedUsersResponse(BaseModel):
    total: int
    page: int
    page_size: int
    total_pages: int
    users: List[UserResponse]
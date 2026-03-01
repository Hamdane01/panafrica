from fastapi import HTTPException
from pydantic import BaseModel, Field, EmailStr
from datetime import datetime
from typing import List, Optional
from app.schemas.v1.role import RoleMinOut, RoleOut
from app.schemas.v1.country import Country
from app.schemas.v1.currency import Currency
from app.models.v1.school import Type  # Assuming this exists

# Base model for user information.
class UserBase(BaseModel):
    first_name: str = Field(..., min_length=3, description="User's first name (min 3 characters)")
    last_name: str = Field(..., min_length=3, description="User's last name (min 3 characters)")
    email: EmailStr = Field(..., description="User's email address")
    phone: str = Field(..., pattern=r"^\+?[1-9][0-9]{7,14}$", description="User's phone number in international format")
    address: Optional[str] = Field(None, description="User's address")
    
    # Unique identifier of the country (must be greater than 0).
    country_id: Optional[int] = Field(None, gt=0, description="Country ID")
    
    # Unique identifier of the currency.
    currency_id: Optional[int] = Field(None, description="Currency ID")
    
    # Unique identifier of the school.
    school_id: Optional[int] = Field(None, description="School ID")

# Input model for creating a user with a role.
class UserInput(UserBase):
    role_id: Optional[int] = Field(None, gt=0, description="ID of the user's role (must be greater than 0)")

# Model for changing user password.
class UserPasswordInput(BaseModel):
    old_password: str = Field(..., description="User's current password")
    new_password: str = Field(..., description="User's new password")

    @classmethod
    def validate(cls, user: 'UserPasswordInput') -> None:
        password_validator(user.new_password)

# Input model for users associated with a school.
class SchoolUserInput(UserBase):
    is_active: Optional[bool] = Field(True, description="Indicates whether the user is active")
    school_name: Optional[str] = Field(None, min_length=3, description="Name of the school (min 3 characters)")
    school_email: Optional[EmailStr] = Field(None, description="School's email address")
    school_phone: Optional[str] = Field(None, pattern=r"^\+?[1-9][0-9]{7,14}$", description="School's phone number in international format")
    type: Optional[Type] = Field(None, description="Type of the school")
    school_country_id: Optional[int] = Field(None, gt=0, description="School's country ID")
    school_city_id: Optional[int] = Field(None, gt=0, description="School's city ID")

# Input model for searching users with optional filters.
class SearchUsersInput(BaseModel):
    search: Optional[str] = Field('', description="Search keyword (default: empty string)")
    created_by_id: Optional[int] = Field(None, description="Filter by creator's ID")
    role_id: Optional[int] = Field(None, description="Filter by role ID")

# Detailed user model that includes additional fields and relations.
class User(UserBase):
    id: int = Field(..., description="Unique identifier of the user")
    is_active: bool = Field(..., description="Indicates whether the user is active")
    password: str = Field(..., description="User's password (hashed)")
    profile: Optional[str] = Field(None, description="User profile details or link")
    created_by_id: Optional[int] = Field(None, description="ID of the user who created this user")
    created_by: Optional['User'] = None  # Recursive relation to the creator
    country: Optional[Country] = None
    currency: Optional[Currency] = None
    created_at: datetime = Field(..., description="Timestamp when the user was created")
    updated_at: datetime = Field(..., description="Timestamp when the user was last updated")
    # Roles are now returned as RoleOut objects.
    roles: List[RoleMinOut] = Field(..., description="List of roles assigned to the user")
    # Replace the old user_permissions with permissions aggregated from the model.
    permissions: List[str] = Field(..., description="Aggregated list of unique permission IDs from the user's roles")

    class Config:
        from_attributes = True

# Schema for outputting minimal user information (without sensitive data)
class UserOut(BaseModel):
    id: int = Field(..., description="Unique identifier for the user")
    email: EmailStr = Field(..., description="User's email address")
    name: Optional[str] = Field(None, description="User's name")
    is_active: bool = Field(..., description="Indicates whether the user is active")

    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    name: str = Field(..., description="Name of the user")
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., description="User's password")

    class Config:
        from_attributes = True

class LoginRequest(BaseModel):
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., description="User's password")

class Token(BaseModel):
    user: User
    access_token: str = Field(..., description="Access token")
    refresh_token: str = Field(..., description="Refresh token")
    token_type: str = Field(..., description="Token type (e.g., Bearer)")

class RefreshToken(BaseModel):
    access_token: str = Field(..., description="Access token")
    refresh_token: str = Field(..., description="Refresh token")
    token_type: str = Field(..., description="Token type")

class TokenData(BaseModel):
    email: Optional[str] = Field(None, description="User's email address")

class TokenRefreshRequest(BaseModel):
    refresh_token: str = Field(..., description="Refresh token")

def password_validator(password: str) -> None:
    """
    Validates the given password against specific security rules.

    Requirements:
    - Minimum 8 characters long.
    - At least one uppercase letter.
    - At least one lowercase letter.
    - At least one digit.
    - At least one special character (@$!%*?&#).

    Raises:
        HTTPException: If any requirement is not met.
    """
    if len(password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters long.")
    if not any(char.isupper() for char in password):
        raise HTTPException(status_code=400, detail="Password must contain at least one uppercase letter.")
    if not any(char.islower() for char in password):
        raise HTTPException(status_code=400, detail="Password must contain at least one lowercase letter.")
    if not any(char.isdigit() for char in password):
        raise HTTPException(status_code=400, detail="Password must contain at least one digit.")
    if not any(char in '@$!%*?&#' for char in password):
        raise HTTPException(status_code=400, detail="Password must contain at least one special character.")

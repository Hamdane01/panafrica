from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional
from app.schemas.v1.permission import PermissionOut, PermissionsGroupOut, PermissionsCategoryEnum
from app.schemas.v1.permissions_category import PermissionsCategoryOut  # Import the enum

class RoleBase(BaseModel):
    name: str = Field(..., min_length=3, description="Name of the role")
    description: Optional[str] = Field(None, description="Description of the role")

class RoleInput(RoleBase):
    category_permission_id: PermissionsCategoryEnum = Field(
        ...,
        description="Identifier for the permission category associated with the role (validated against an enum)"
    )
    permissions_array: List[str] = Field(
        ...,
        description="List of permission IDs to assign to the role"
    )
        
    
class RolePermissionsIdsInput(BaseModel):
    permissions: List[str] = Field(
        ...,
        description="List of permission IDs to assign to the role"
    )

class RoleUserIdsInput(BaseModel):
    user_ids: List[int] = Field(
        ...,
        description="List of user IDs to assign the role to"
    )

class RoleMinOut(RoleBase):
    id: int = Field(..., description="Unique identifier for the role")
    category_permission_id: PermissionsCategoryEnum = Field(
        ...,
        description="Identifier for the permission category associated with the role (validated against an enum)"
    )

class RoleOut(RoleBase):
    id: int = Field(..., description="Unique identifier for the role")
    active: bool = Field(
        True,
        description="Status indicating if the role is active"
    )
    is_default: bool = Field(
        False,
        description="Indicates if this role is the default role for its permission category"
    )
    category_permission_id: PermissionsCategoryEnum = Field(
        ...,
        description="Identifier for the permission category associated with the role (validated against an enum)"
    )
    category_permission: PermissionsCategoryOut = Field(
        ...,
        description="Permission category associated with the role"
    )
    created_at: datetime = Field(..., description="Timestamp when the role was created")
    updated_at: datetime = Field(..., description="Timestamp when the role was last updated")
    permissions: List[PermissionOut] = Field(
        [],
        description="List of permission IDs dedicated to the role"
    )
    
    permissions_array: List[str] = Field(
        [],
        description="List of permission IDs dedicated to the role"
    )
    permissions_groups: List[PermissionsGroupOut] = Field(
        [],
        description="List of permission groups associated with the role"
    )

    class Config:
        from_attributes = True


class UserOut(BaseModel):
    id: int = Field(..., description="Unique identifier for each user")
    first_name: str = Field(..., description="User's first name")
    last_name: str = Field(..., description="User's last name")
    email: str = Field(..., description="User's email address")
    phone: str = Field(..., description="User's phone number")
    address: Optional[str] = Field(None, description="User's address")
    created_at: datetime = Field(..., description="Timestamp when the user was created")
    updated_at: datetime = Field(..., description="Timestamp when the user was last updated")

    class Config:
        from_attributes = True

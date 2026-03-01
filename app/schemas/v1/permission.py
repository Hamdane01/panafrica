from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional
from enum import Enum

class PermissionsCategoryEnum(str, Enum):
    TLS_ADMIN = "tls_admin"
    TLS_AGENT = "tls_agent"
    SCHOOL_ADMIN = "school_admin"
    SCHOLARSHIP_ORGANIZATION = "scholarship_organization"
    MINISTRY = "ministry"
    EMBASSY = "embassy"

class PermissionOut(BaseModel):
    """
    Schema representing a permission, with all its details.
    """
    id: str = Field(..., description="Unique identifier for the permission")
    name: str = Field(..., description="Name of the permission")
    description: Optional[str] = Field(None, description="Description of the permission")
    category_permission_id: PermissionsCategoryEnum = Field(
        ..., 
        description="Identifier of the permission category this permission belongs to (validated against an enum)"
    )
    permissions_groupes_id: str = Field(..., description="Identifier of the permission group this permission belongs to")
    created_at: datetime = Field(..., description="Timestamp when the permission was created")

    class Config:
        from_attributes = True

class PermissionsGroupOut(BaseModel):
    """
    Schema representing a permission group with its nested permissions.
    """
    id: str = Field(..., description="Unique identifier for the permission group")
    name: str = Field(..., description="Name of the permission group")
    description: Optional[str] = Field(None, description="Description of the permission group")
    created_at: datetime = Field(..., description="Timestamp when the permission group was created")
    permissions: List[PermissionOut] = Field(
        ...,
        description="List of permissions within this group, each including all detailed information"
    )

    class Config:
        from_attributes = True

class HasPermissionsRequest(BaseModel):
    token: str
    permission_ids: List[str]
    _or: bool = False
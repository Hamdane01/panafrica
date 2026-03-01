from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from app.models.v1.permissions_category import PermissionsCategoryEnum
# Optionally, if you want to include permissions, import the PermissionOut schema:

class PermissionsCategoryOut(BaseModel):
    id: PermissionsCategoryEnum = Field(..., description="Unique identifier for the category, e.g., 'tls_admin'.")
    name: str = Field(..., description="Name of the permission category, e.g., 'Admin TLS'.")
    description: Optional[str] = Field(None, description="Description of the permission category.")
    hierarchy_level: int = Field(..., description="The level in the hierarchy (e.g., 1 for highest, 2, or 3).")
    created_at: datetime = Field(..., description="Timestamp when the category was created.")
    # If you want to include a list of permissions in the output, uncomment the following line:
    # permissions: List[PermissionOut] = Field([], description="List of Permission objects associated with the category.")

    class Config:
        from_attributes = True

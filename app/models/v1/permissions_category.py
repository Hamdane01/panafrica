from enum import Enum
from typing import Optional
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Integer, func, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.utils.database import Base

class PermissionsCategoryEnum(str, Enum):
    TLS_ADMIN = "tls_admin"
    TLS_AGENT = "tls_agent"
    SCHOOL_ADMIN = "school_admin"
    SCHOLARSHIP_ORGANIZATION = "scholarship_organization"
    MINISTRY = "ministry"
    EMBASSY = "embassy"

class PermissionsCategory(Base):
    """
    Model representing permission categories in the system.
    
    Attributes:
        id: Unique identifier for the category, represented as an enum, e.g., PermissionsCategoryEnum.TLS_ADMIN.
        name: Name of the permission category, e.g., 'Admin TLS'.
        description: Description of the permission category.
        hierarchy_level: The level in the hierarchy (e.g., 1 for highest, 2, or 3).
        created_at: Timestamp when the category was created.
    
    Relationships:
        permissions: List of Permission objects associated with this permission category.
    """
    __tablename__ = "permissions_categories"

    id = Column(
        SQLEnum(PermissionsCategoryEnum, name="permissions_category_enum"),
        primary_key=True,
        index=True,
        doc="Unique identifier for the category, e.g., 'tls_admin'."
    )
    name = Column(String, nullable=False, doc="Name of the permission category, e.g., 'Admin TLS'.")
    description = Column(Text, nullable=True, doc="Description of the permission category.")
    hierarchy_level = Column(Integer, nullable=False, doc="The level in the hierarchy (e.g., 1 for highest, 2, or 3).")
    created_at = Column(DateTime, default=func.now(), doc="Timestamp when the category was created.")
    
    # Relationship to Permission:
    # This creates a one-to-many relationship where one PermissionsCategory can be linked to multiple Permission entries.
    permissions = relationship("Permission", back_populates="permission_category")
    roles = relationship("Role", back_populates="category_permission")
    
    def __repr__(self) -> str:
        """
        Return a string representation of the PermissionsCategory instance.
        
        Returns:
            A string in the format "<PermissionsCategory(id=<id>, name=<name>, hierarchy_level=<hierarchy_level>)>".
        """
        return f"<PermissionsCategory(id={self.id}, name={self.name}, hierarchy_level={self.hierarchy_level})>"

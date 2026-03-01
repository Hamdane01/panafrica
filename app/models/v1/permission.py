from sqlalchemy import Column, String, Text, Boolean, DateTime, ForeignKey, func, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.models.v1.permissions_category import PermissionsCategoryEnum
from app.utils.database import Base
from app.models.v1.role_permission import role_permissions


class Permission(Base):
    """
    Model representing a permission in the system.
    
    Attributes:
        id: Unique identifier for the permission, e.g., 'add_user'.
        name: Name of the permission.
        category_permission_id: Identifier of the permission category this permission belongs to.
        permissions_groupes_id: Identifier of the permission group this permission belongs to.
        description: Description of the permission.
        created_at: Timestamp when the permission was created.
    
    Relationships:
        permission_category: The PermissionsCategory object this permission belongs to.
        permissions_groupe: The PermissionsGroup object this permission belongs to.
        roles: List of Role objects associated with this permission through the role_permissions association table.
    """
    __tablename__ = "permissions"

    id = Column(String, primary_key=True, index=True, doc="Unique identifier for the permission, e.g., 'add_user'.")
    name = Column(String, nullable=False, doc="Name of the permission.")
    category_permission_id = Column(
        SQLEnum(PermissionsCategoryEnum, name="permissions_category_enum"),
        ForeignKey("permissions_categories.id"), 
        nullable=False, 
        doc="Identifier of the permission category this permission belongs to."
    )
    permissions_groupes_id = Column(
        String, 
        ForeignKey("permissions_groupes.id"), 
        nullable=False, 
        doc="Identifier of the permission group this permission belongs to."
    )
    description = Column(Text, nullable=True, doc="Description of the permission.")
    created_at = Column(DateTime, default=func.now(), doc="Timestamp when the permission was created.")

    # Relationship to PermissionsCategory:
    # This defines the many-to-one relationship from Permission to PermissionsCategory.
    permission_category = relationship("PermissionsCategory", back_populates="permissions")
    
    # Relationship to PermissionsGroup:
    # This defines the many-to-one relationship from Permission to PermissionsGroup.
    permissions_groupe = relationship("PermissionsGroup", back_populates="permissions")

    # Many-to-many relationship with Role:
    # This establishes a many-to-many relationship between Permission and Role
    # through the association table "role_permissions".
    roles = relationship("Role", secondary=role_permissions, back_populates="permissions")

    def __repr__(self) -> str:
        """
        Return a string representation of the Permission instance.
        
        Returns:
            A string in the format "<Permission(id=<id>, name=<name>)>".
        """
        return f"<Permission(id={self.id}, name={self.name})>"

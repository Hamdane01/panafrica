from typing import List
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, func, Enum as SQLEnum
from sqlalchemy.orm import relationship, object_session
from app.models.v1.permissions_category import PermissionsCategoryEnum
from app.schemas.v1.permission import PermissionOut, PermissionsGroupOut
from app.utils.database import Base
from app.models.v1.user_role import user_roles
from app.models.v1.role_permission import role_permissions

class Role(Base):
    """
    Model representing a role in the system.

    Attributes:
        id: Unique identifier for the role.
        name: Name of the role.
        description: Description of the role.
        active: Boolean indicating whether the role is active.
        is_default: Boolean indicating if this role is the default role for its permission category.
        category_permission_id: Identifier for the permission category associated with the role.
        created_at: Timestamp when the role was created.
        updated_at: Timestamp when the role was last updated.

    Relationships:
        permissions: List of Permission objects associated with this role through the role_permissions association table.
        users: List of User objects associated with this role through the user_roles association table.
    """
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True, doc="Unique identifier for the role.")
    name = Column(String, nullable=False, doc="Name of the role.")
    description = Column(Text, nullable=True, doc="Description of the role.")
    active = Column(Boolean, default=True, doc="Status indicating if the role is active.")
    is_default = Column(Boolean, default=False, doc="Indicates if this role is the default role for the associated permission category.")
    category_permission_id = Column(
        SQLEnum(PermissionsCategoryEnum, name="permissions_category_enum"),
        ForeignKey("permissions_categories.id"),
        nullable=False,
        doc="Identifier for the permission category associated with the role."
    )
    created_at = Column(DateTime, default=func.now(), doc="Timestamp when the role was created.")
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), doc="Timestamp when the role was last updated.")

    # Relationships
    permissions = relationship("Permission", secondary=role_permissions, back_populates="roles")
    users = relationship("User", secondary=user_roles, back_populates="roles")
    category_permission = relationship("PermissionsCategory", back_populates="roles")

    @property
    def permissions_array(self) -> List:
        """Return the list of permission IDs associated with the role."""
        return [permission.id for permission in self.permissions]
    
    @property
    def permissions_groups(self) -> List[PermissionsGroupOut]:
        """
        Returns a list of permission groups associated with the role.
        
        For each permission linked to the role, this property groups permissions by their corresponding
        permission group. Each group is converted to the Pydantic schema (PermissionsGroupOut) and the 
        associated permissions (converted to PermissionOut) are appended to the group's "permissions" field.
        """
        groups_dict = {}
        # Iterate over the permissions associated with the role
        for permission in self.permissions:
            group_id = permission.permissions_groupes_id
            # If the group is not already added, convert it to a Pydantic schema
            if group_id not in groups_dict:
                group_out = PermissionsGroupOut.from_orm(permission.permissions_groupe)
                # Initialize the "permissions" field as an empty list
                group_out.permissions = []
                groups_dict[group_id] = group_out
            # Append the permission (converted to PermissionOut) to the group's permissions list
            groups_dict[group_id].permissions.append(PermissionOut.from_orm(permission))
        return list(groups_dict.values())

    def __repr__(self) -> str:
        """
        Return a string representation of the Role instance.
        """
        return f"<Role(id={self.id}, name={self.name}, active={self.active}, is_default={self.is_default})>"

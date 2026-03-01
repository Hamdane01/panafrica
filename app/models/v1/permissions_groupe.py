# permissions_groupe.py
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, func
from sqlalchemy.orm import relationship
from app.utils.database import Base


class PermissionsGroup(Base):
    """
    Model representing a group of permissions in the system.
    
    Attributes:
        id: Unique identifier for the permission group.
        name: Name of the permission group.
        description: Description of the permission group.
        created_at: Timestamp when the permission group was created.
    
    Relationships:
        permissions: List of Permission objects associated with this permission group.
    """
    __tablename__ = "permissions_groupes"

    id = Column(String, primary_key=True, index=True, doc="Unique identifier for the permission group.")
    name = Column(String, nullable=False, doc="Name of the permission group.")
    description = Column(Text, nullable=True, doc="Description of the permission group.")
    created_at = Column(DateTime, default=func.now(), doc="Timestamp when the permission group was created.")
    
    # Relationship to Permission:
    # This establishes a one-to-many relationship where one PermissionsGroup can have multiple Permission entries.
    permissions = relationship("Permission", back_populates="permissions_groupe")

    def __repr__(self) -> str:
        """
        Return a string representation of the PermissionsGroup instance.
        
        Returns:
            A string in the format "<PermissionsGroup(id=<id>, name=<name>)>".
        """
        return f"<PermissionsGroup(id={self.id}, name={self.name})>"

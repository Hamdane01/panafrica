from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SqlEnum,ForeignKey,Boolean
from sqlalchemy.sql import func
from app.utils.database import Base
from sqlalchemy.orm import relationship
from app.models.v1.gallery_website_image import *
from enum import Enum

class ContentStatus(str, Enum):
    
    """Content statuses: active, inactive, draft, archived, pending_review, published."""

    active = "active"
    inactive = "inactive"
    draft = "draft"
    archived = "archived"
    pending_review = "pending_review"
    published = "published"
    
class Gallery(Base):
    __tablename__ = "galleries"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=True, doc="Title of the gallery")
    description = Column(Text, nullable=True, doc="Description of the gallery")
    onlive = Column(Boolean, default=False, doc="Whether the gallery is live on the website")
    status = Column(SqlEnum(ContentStatus), nullable=False, default=ContentStatus.active, 
                    doc="Current status of the gallery, e.g., active or archived")

    # Foreign key linking to the user who created this gallery
    created_by_id = Column(Integer, ForeignKey("users.id"), doc="ID of the user who created this gallery")
    created_by = relationship("User", back_populates="galleries", doc="User who created this gallery")

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now(), doc="Record creation timestamp")
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), doc="Record last updated timestamp")

    # Relationship with WebsiteImage
    website_images = relationship("WebsiteImage", secondary=gallery_website_images, back_populates="galleries", doc="Images associated with this gallery")
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SqlEnum,ForeignKey
from sqlalchemy.sql import func
from app.utils.database import Base
from enum import Enum
from sqlalchemy.orm import relationship
from app.models.v1.gallery_website_image import *
from app.models.v1.gallery import Gallery

class ContentStatus(str, Enum):
    
    """Content statuses: active, inactive, draft, archived, pending_review, published."""

    active = "active"
    inactive = "inactive"
    draft = "draft"
    archived = "archived"
    pending_review = "pending_review"
    published = "published"

class WebsiteImage(Base):

    """
    WebsiteImage model for storing information about images on the website.
    """

    __tablename__ = "website_images"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=True, doc="Title of the image")
    sub_title = Column(String, nullable=True, doc="Subtitle or secondary title of the image")
    description = Column(Text, nullable=True, doc="Description of the image")
    image_url = Column(String, nullable=False, doc="URL to the image file")
    status = Column(SqlEnum(ContentStatus), nullable=False, default=ContentStatus.active,
                    doc="Current status of the image (e.g., active, archived)")

    # Foreign key linking to the user who created this image
    created_by_id = Column(Integer, ForeignKey("users.id"), doc="ID of the user who created this image")
    created_by = relationship("User", back_populates="website_images", doc="User who created this image")

    # Optional relationship with Gallery
    #gallery_id = Column(Integer, ForeignKey("galleries.id"), nullable=True, doc="ID of the associated gallery")
    galleries = relationship("Gallery", secondary=gallery_website_images, back_populates="website_images", doc="Gallery that this image belongs to, if any")

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now(), doc="Record creation timestamp")
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), doc="Record last updated timestamp")
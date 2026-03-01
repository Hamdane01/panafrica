from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional
from app.models.v1.website_image import ContentStatus
from fastapi import UploadFile, Form, File
from app.schemas.v1.user import *
from app.schemas.v1.website_image import *
from enum import Enum

# Enum for sorting fields
class SortBy(str, Enum):
    """Defines fields that can be used for sorting gallery records."""

    title = "title"
    status = "status"

# Base model for gallery content, used as a base schema for input and other schemas
class GalleryBase(BaseModel):


    # Title of the gallery, optional with minimum and maximum character limits
    title: str = Field(..., min_length=3, max_length=255, description="Title of the gallery, between 3 and 255 characters")
    
    # Description of the gallery, optional with a maximum character limit
    description: Optional[str] = Field(None, max_length=500, description="Optional description of the gallery, up to 500 characters")
    
    # Onlive status of the gallery, indicating if it is currently live
    onlive: Optional[bool] = Field(False, description="Indicates if the gallery is live (default: False)")
    
    # Status of the gallery, using ContentStatus Enum to define allowed states
    status: Optional[ContentStatus] = Field(ContentStatus.active, description="Status of the gallery, defaulting to active")

# Model for inputting gallery information, extending GalleryBase with additional fields
class GalleryInput(GalleryBase):


    # List of IDs for images associated with this gallery
    website_image_ids: Optional[List[int]] = Field(default=[], description="List of IDs for images in this gallery")


class SearchGalleriesInput(BaseModel):

    # Optional search string for filtering galleries

    search: Optional[str] = Field(
        default="", 
        description="Optional search term to filter galleries by title or description"
    )
    status:Optional[ContentStatus] = Field(
        default=None, 
        description="Optional status to filter galleries by status"
    )
    sort_by: SortBy = Field(default=SortBy.title, description="Field to sort results by.")
    order: str = Field(default='asc', description="Sort order: 'asc' for ascending or 'desc' for descending.")

# Model for Gallery or extended gallery details, with additional fields for database representation
class Gallery(GalleryBase):


    # Unique identifier for the gallery
    id: int
    
    # ID of the user who created the gallery, if available
    created_by_id: Optional[int] = Field(None, description="ID of the user who created the gallery")
    
    # User object of the creator, if available (Optional relationship)
    created_by: Optional[User] = Field(None, description="User object of the creator")
    
    # List of images associated with the gallery
    website_images: Optional[List[WebsiteImage]] = Field(default=[], description="List of images associated with the gallery")
    
    # Timestamps for when the gallery was created and last updated
    created_at: datetime = Field(..., description="Timestamp of gallery creation")
    updated_at: datetime = Field(..., description="Timestamp of the last update")

    # ORM mode enabled for compatibility with SQLAlchemy models
    class Config:
        from_attributes = True
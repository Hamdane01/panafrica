from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from app.models.v1.website_image import ContentStatus
from fastapi import UploadFile, File
from app.schemas.v1.user import *
from enum import Enum

# Enum for sorting fields
class SortBy(str, Enum):
    """Defines fields that can be used for sorting Website Image records."""
    
    title = "title"
    status = "status"
    gallery = "gallery"


# Base model for website images, used as a base schema for input and other schemas
class WebsiteImageBase(BaseModel):


    # Title of the image, optional with minimum and maximum character limits
    title: Optional[str] = Field(None, min_length=3, max_length=255, description="Title of the image, between 3 and 255 characters")
    
    # Subtitle of the image, optional with minimum and maximum character limits
    sub_title: Optional[str] = Field(None, min_length=3, max_length=255, description="Subtitle of the image, between 3 and 255 characters")
    
    # Description of the image, optional with a maximum character limit
    description: Optional[str] = Field(None, max_length=500, description="Optional description of the image, up to 500 characters")
    
    # ID of the gallery this image belongs to, optional and must be positive if provided
    #gallery_id: Optional[int] = Field(None, gt=0, description="ID of the associated gallery, must be positive if provided")
    
    # Status of the image, with ContentStatus Enum for allowed states
    status: Optional[ContentStatus] = Field(ContentStatus.active, description="Status of the image (active, inactive, etc.)")

# Input model for creating a website image, extending WebsiteImageBase with an image file upload
class WebsiteImageInput(WebsiteImageBase):


    # Required image file for upload
    image_file: UploadFile = File(..., description="Image file to upload (required)")

class SearchWebsiteImagesInput(BaseModel):

    # Optional search string for filtering Website Images

    search: Optional[str] = Field(
        default="", 
        description="Optional search term to filter Website Images by title or description"
    )
    status:Optional[ContentStatus] = Field(
        default=None, 
        description="Optional status to filter Website Images by status"
    )
    gallery_id:Optional[int] = Field(
        default=None, gt=0,
        description="Optional gallery id to filter Website Images by gallery id"
    )
    sort_by: SortBy = Field(default=SortBy.title, description="Field to sort results by.")
    order: str = Field(default='asc', description="Sort order: 'asc' for ascending or 'desc' for descending.")


# Extended model for website images with additional fields for database representation
class WebsiteImage(WebsiteImageBase):


    # Unique identifier for the image
    id: int
    
    # URL where the image is stored
    image_url: str = Field(..., description="URL of the stored image")
    
    # ID of the user who created the image, optional
    created_by_id: Optional[int] = Field(None, description="ID of the user who created the image")
    
    # User object of the creator, if available (Optional relationship)
    created_by: Optional[User] = Field(None, description="User object of the creator")
    
    # Timestamps for when the image was created and last updated
    created_at: datetime = Field(..., description="Timestamp when the image was created")
    updated_at: datetime = Field(..., description="Timestamp of the last update to the image")

    # ORM mode enabled for compatibility with SQLAlchemy models
    class Config:
        from_attributes = True
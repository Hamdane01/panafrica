from pydantic import BaseModel, Field,validator
from datetime import datetime
from app.schemas.v1.student import Student
from app.schemas.v1.school_site import SchoolSite
from typing import List, Optional

class RatingBase(BaseModel):
    comment: str = Field(..., max_length=500, description="Optional comment, max length 500 characters")
    rating: float = Field(..., ge=1.0, le=5.0, description="Rating between 1 and 5")
    #student_id: int = Field(..., description="ID of the student giving the rating")
    school_site_id: Optional[int] = Field(None, ge=0, description="ID of the school site being rated")

    @validator("comment")
    def comment_length(cls, v):
        if len(v) > 500:
            raise ValueError("Comment cannot be longer than 500 characters")
        return v

   

class RatingInput(RatingBase):
    pass

class Rating(RatingBase):
    id: int  # Unique ID for the contact.
    created_at: datetime  # When the contact was created.
    updated_at: datetime  # When the contact was last updated.
    student: Student # student giving the rating
    school_site:  Optional[SchoolSite]=None # school site being rated
    is_active:bool

    class Config:
        from_attributes = True
        

class RatingDistribution(BaseModel):
    """Distribution of ratings by star count."""
    stars: int
    count: int
    percentage: int

    class Config:
        from_attributes = True


class ReviewData(BaseModel):
    """Individual review data."""
    id: int
    author: str
    avatar: str
    rating: int
    date: str
    title: str
    content: str
    helpful: int
    program: str

    class Config:
        from_attributes = True


class SiteStat(BaseModel):
    """Site statistics."""
    value: str
    label: str

    class Config:
        from_attributes = True


class RatingSummary(BaseModel):
    """Rating summary data."""
    total_reviews: int
    average_rating: float
    school_site_name: str

    class Config:
        from_attributes = True


class SchoolSiteRatingData(BaseModel):
    """Complete rating data for a school site."""
    rating_distribution: List[RatingDistribution]
    reviews: List[ReviewData]
    stats: List[SiteStat]
    summary: RatingSummary

    class Config:
        from_attributes = True


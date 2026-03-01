from pydantic import BaseModel,Field
from datetime import datetime
from app.schemas.v1.country import Country
from typing import Optional

class NationalityBase(BaseModel):
    # The name of the nationality, must be at least 3 characters long
    name: str = Field(..., min_length=3)
    
    # The ID of the country associated with the nationality, must be a positive integer
    country_id: int = Field(..., gt=0)

class NationalityInput(NationalityBase):
    # Input class for creating or updating a nationality, no additional fields
    pass

class Nationality(NationalityBase):
    # Unique identifier for the nationality
    id: int
    
    # Indicates whether the nationality is active, defaults to True
    is_active: Optional[bool] = True
    
    # Timestamp when the nationality was created
    created_at: datetime
    
    # Timestamp when the nationality was last updated
    updated_at: datetime
    
    # The country associated with the nationality
    country: Country

    class Config:
        # Configures the model to work with ORM, allowing it to interact with SQLAlchemy models
        from_attributes = True

from pydantic import BaseModel, Field
from typing import Annotated
from datetime import datetime
from typing import List

class CountryBase(BaseModel):
    # Name of the country, must be at least 3 characters long
    name: str = Field(..., min_length=3)
    # Country phone code, must be at least 3 characters long
    country_phone_code: Annotated[str, Field(pattern=r'^\+\d{2,4}$')]
    # ISO code of the country, must be at least 2 characters long
    country_iso: Annotated[str, Field(pattern=r'^\w{2}$')]

class CountryInput(CountryBase):
    # Inherits from CountryBase, allowing for additional input-specific fields if needed
    pass

class Country(CountryBase):
    # Unique identifier for the country
    id: int
    
    # Timestamps for tracking when the country was created and last updated
    created_at: datetime
    updated_at: datetime

    class Config:
        # Enable ORM mode to allow compatibility with SQLAlchemy models
        from_attributes = True

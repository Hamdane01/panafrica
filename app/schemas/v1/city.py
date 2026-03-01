from pydantic import BaseModel,Field
from datetime import datetime
from app.schemas.v1.country import Country
from typing import Optional,List


class CountryOutput(BaseModel):
    # Unique identifier for the country
    id: int
    
    # Name of the country
    name: str
    
    # ISO code of the country
    country_iso: str
    
    # Phone code of the country
    country_phone_code: str

class CityBase(BaseModel):
    # Name of the city, must be at least 3 characters long
    name: str = Field(..., min_length=2)
    
    # ID of the country to which the city belongs, must be greater than 0
    country_id: int = Field(..., gt=0)

class CityInput(CityBase):
    # Inherits from CityBase, can be extended for input-specific attributes
    pass

class SearchCitiesInput(BaseModel):
    # Optional search term for filtering cities, defaults to an empty string
    search: Optional[str] = ''
    
    # Optional country ID for filtering cities by country
    country_ids: Optional[List[int]] = None
    
    # Optional nationality ID for additional filtering criteria
    nationality_id: Optional[int] = None

class City(CityBase):
    # Unique identifier for the city
    id: int
    
    # Optional flag indicating if the city is active, defaults to True
    is_active: Optional[bool] = True
    
    # Timestamps for tracking when the city was created and last updated
    created_at: datetime
    updated_at: datetime
    
    # Reference to the associated Country object
    country: CountryOutput

    class Config:
        # Enable ORM mode to allow compatibility with SQLAlchemy models
        from_attributes = True
from pydantic import BaseModel,Field,EmailStr,validator
from datetime import datetime
from typing import List,Optional
from app.schemas.v1.user import User
from app.schemas.v1.country import Country
from app.schemas.v1.city import City
from app.models.v1.school import Type
from app.models.v1.filiere import TrainingType
import re

from enum import Enum

#Enum for sorting options available for schools.
class SortBy(str, Enum):
    creation_date="creation_date"
    name = "name" #Sort by school name
    type = "type" #Sort by school type.
    
    
class SchoolBase(BaseModel):
    # Name of the school, must be at least 3 characters long
    name: str = Field(..., min_length=3)

    # Type of the school, represented by the Type enum
    type: Type
    
    # Country ID, must be a positive integer
    country_id: int = Field(..., gt=0)

    # City ID, Optional
    city_id: Optional[int] = Field(None, gt=0)


    # Optional website URL for the school
    website: Optional[str] = None
    @validator('website')
    def validate_website(cls, value):
        if value and not re.match(r"^https?://", value):
            raise ValueError("L'URL du site Web doit commencer par http:// ou https://")
        return value
    
    @validator('website', pre=True)
    def normalize_website(cls, v):
        if v and not v.startswith(('http://', 'https://')):
            return f'https://{v}'
        return v

    # Optional description of the school
    description: Optional[str] = None

    # Ensure a valid year
    year_founded: Optional[int] = Field(None)
    @validator('year_founded')
    def validate_year_founded(cls, value):
        year_founded = value
        if year_founded is not None:
            try:
                year_founded = int(year_founded)  # Convert to integer
            except ValueError:
                raise ValueError("Year founded must be a valid integer.")
            
            if not (1900 <= year_founded <= datetime.now().year):
                raise ValueError("Year founded must be between 1900 and the current year.")
            value = year_founded  # Update the value after conversion
        return value

class SchoolInput(SchoolBase):
    pass

class SearchSchoolsInput(BaseModel):
    # Optional search term to filter schools by name or description
    search: Optional[str] = ''

    # Optional filter by school type, using the Type enum
    type: Optional[Type] = None

    # Optional price
    price: Optional[List[int]] = [0,0]

    # Sort schools by specified field, defaulting to sorting by name
    sort_by: SortBy = SortBy.name

    # Order of sorting, defaulting to ascending ('asc')
    order: str = 'asc'


class School(SchoolBase):
    # Unique identifier for the school
    id: int

    # Optional logo URL for the school
    logo: Optional[str] = None
    
    #The Owner of this school  (optional, recursive relation).
    #user : Optional[User] = None 
    
    #The Country of this school  (optional, recursive relation).
    country : Optional[Country] = None 

    #The City of this school  (optional, recursive relation).
    city : Optional[City] = None 


    # Timestamp for when the school was created
    created_at: datetime

    # Timestamp for the last update to the school's information
    updated_at: datetime

    class Config:
        # Enable ORM mode to allow compatibility with SQLAlchemy models
        from_attributes = True
from pydantic import BaseModel,Field,EmailStr,validator, field_validator
from fastapi import HTTPException
from app.schemas.v1.city import City
from app.schemas.v1.country import Country
from app.schemas.v1.filiere import Filiere
from app.schemas.v1.user import User
from datetime import datetime
from typing import List,Optional
from app.schemas.v1.training_level import TrainingLevel
from app.schemas.v1.school import School
from app.models.v1.school import Type
from app.models.v1.school_site import Language
from app.models.v1.filiere import TrainingType
from app.models.v1.rating import Rating
from enum import Enum
import re

PHONE_PATTERN = r"^\+?[1-9][0-9]{7,14}$"


#Enum for sorting options available for school sites.
class SortBy(str, Enum):
    creation_date="creation_date"
    name = "name" #Sort by school site name
    type = "type" #Sort by school site type.
    country = "country" # Sort by country name.
    city = "city" # Sort by city name
    user = "user" # Sort by user associated with the school site.
    filiere = "filiere" # Sort by the associated filiere.
    training_type = "training_type" # Sort by the type of training offered.
    formation_duration = "formation_duration" # Sort by the duration of the formation.
    domain = "domain" # Sort by the domain of study
    training_level = "training_level" # Sort by the training level offered.
    min_education_level = "min_education_level" #Sort by the minimum education level required.
    price = "price" 
    rating = "rating"
    
class SchoolSiteBase(BaseModel):
    # Name of the school site, must be at least 3 characters long
    name: str = Field(..., min_length=3)

    # # Email address of the school site, must follow standard email format
    # email: EmailStr

    # # Phone number of the school site, must match international format
    # phone: str = Field(..., pattern=r"^\+?[1-9][0-9]{7,14}$")
    
    emails: Optional[List[str]] = Field(
        None, description="List of valid email addresses"
    )
    
    @validator("emails", pre=True, each_item=True)
    def validate_emails(cls, value):
        if value and (not isinstance(value, str) or "@" not in value):
            raise HTTPException(

                status_code=400, detail="Invalid email format")
        return value
    
    phones: Optional[List[str]] = Field(
        None, description="Phone numbers must follow the E.164 international format"
    )

    @field_validator("phones", mode="before")
    @classmethod
    def validate_phones(cls, phones):
        """ Validates that each phone number follows the E.164 format """
        if phones is None:
            return phones

        if not isinstance(phones, list):
            raise HTTPException(
                status_code=400, detail="phones must be a list of strings")

        for phone in phones:
            if phone and not re.match(PHONE_PATTERN, phone):
                raise HTTPException(
                    status_code=400, detail=f"Invalid phone number: {phone}")

        return phones

    # Type of the school site, represented by the Type enum
    #type: Type

    # Optional website URL for the school site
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

    # Optional physical address of the school site
    address: Optional[str] = None

    # Optional description of the school site
    description: Optional[str] = None

    # Country ID, must be a positive integer
    country_id: int = Field(..., gt=0)

    # City ID, must be a positive integer
    city_id: int = Field(..., gt=0)

    # List of filiere IDs to be associated with this filiere session, must be positive integers
    filiere_ids: Optional[List[int]] = []

    # School ID, must be a positive integer representing the associated school
    school_id: int = Field(..., gt=0)
 
    language: Optional[Language]=None
    
    custom_language: Optional[str] = Field(None, description="Custom language if 'other' is selected")

    @validator("custom_language", pre=True, always=True)
    def check_custom_language(cls, value, values):
        if values.get("language") == Language.other and not value:
            raise HTTPException(
                status_code=400, detail="Custom language must be provided when language is set to 'other'.")
        return value
    
    education_system: Optional[Language]=None
    
    custom_education_system: Optional[str] = Field(None, description="Custom education system if 'other' is selected")

    @validator("custom_education_system", pre=True, always=True)
    def check_custom_education_system(cls, value, values):
        if values.get("education_system") == Language.other and not value:
            raise HTTPException(
                status_code=400, detail="Custom education system must be provided when education system is set to 'other'.")
        return value
    
    services_offered: Optional[List[str]] = []
    
    # Non-negative fee
    average_tuition_fee: Optional[float] = Field(None, gt=0) 

    # List of facilities
    facilities: Optional[str] = None

class SchoolSiteInput(SchoolSiteBase):
    pass

class SearchSchoolSitesInput(BaseModel):
    # Optional search term to filter school sites by name or description
    search: Optional[str] = ''

    # Optional filter by school site type, using the Type enum
    type: Optional[Type] = None

    # Optional filter by country ID, must be a positive integer
    country_ids: Optional[List[int]] = None

    # Optional filter by city ID, must be a positive integer
    city_ids: Optional[List[int]] = None

    # Optional filter by school ID, must be a positive integer representing the associated school
    school_id: Optional[int] = None

    # Optional filter by filiere ID, must be a positive integer
    filiere_ids: Optional[List[int]] = None

    # Optional filter by training type, using the TrainingType enum
    training_type: Optional[TrainingType] = None

    # Optional filter for the duration of the formation, must be a positive integer
    formation_duration: Optional[int] = None

    # Optional filter by domain ID, must be a positive integer
    domain_ids: Optional[List[int]] = None

    # Optional filter by training level ID, must be a positive integer
    training_level_id: Optional[int] = None

    # Optional minimum education level, must be a positive integer
    min_education_level_ids: Optional[List[int]] = None

    # Optional price
    price: Optional[List[int]] = [0,0]

    # Sort school sites by specified field, defaulting to sorting by name
    sort_by: SortBy = SortBy.name

    # Order of sorting, defaulting to ascending ('asc')
    order: str = 'asc'


class SchoolSite(SchoolSiteBase):
    # Unique identifier for the school site
    id: int

    average_rating: float
    count_ratings:Optional[int]=None
    count_one_star_ratings:Optional[int]=None
    count_two_star_ratings:Optional[int]=None
    count_three_star_ratings:Optional[int]=None
    count_four_star_ratings:Optional[int]=None
    count_five_star_ratings:Optional[int]=None

    # Optional logo URL for the school site
    #logo: Optional[str] = None
    
    # Optional signature URL for the school site
    signature: Optional[str] = None

    # Indicates if the school site is currently active, defaulting to True
    is_active: Optional[bool] = True

    # Timestamp for when the school site was created
    created_at: datetime

    # Timestamp for the last update to the school site's information
    updated_at: datetime

    #School associated with the school site, representing the school or university reference
    school: School

    # City where the school site is located
    city: City

    # Country where the school site is located
    country: Country

    # List of filieres (fields of study) offered by the school site
    filieres: List[Filiere]

    # List of training levels available at the school site
    training_levels: List[TrainingLevel]

    class Config:
        # Enable ORM mode to allow compatibility with SQLAlchemy models
        from_attributes = True
        
        
class SchoolSiteResponse(SchoolSiteBase):
    # Unique identifier for the school site
    id: int

    average_rating: float
    count_ratings:Optional[int]=None
    count_one_star_ratings:Optional[int]=None
    count_two_star_ratings:Optional[int]=None
    count_three_star_ratings:Optional[int]=None
    count_four_star_ratings:Optional[int]=None
    count_five_star_ratings:Optional[int]=None

    # Optional logo URL for the school site
    #logo: Optional[str] = None
    
    # Optional signature URL for the school site
    signature: Optional[str] = None

    # Indicates if the school site is currently active, defaulting to True
    is_active: Optional[bool] = True

    # Timestamp for when the school site was created
    created_at: datetime

    # Timestamp for the last update to the school site's information
    updated_at: datetime

    #School associated with the school site, representing the school or university reference
    school: School

    # City where the school site is located
    city: City

    # Country where the school site is located
    # country: Country

    class Config:
        # Enable ORM mode to allow compatibility with SQLAlchemy models
        from_attributes = True
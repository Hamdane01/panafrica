from pydantic import BaseModel,Field,validator,conint,condecimal
from datetime import datetime
from typing import List,Optional
from app.schemas.v1.domain import Domain
from app.schemas.v1.education_level import EducationLevel
from app.models.v1.student_education_level import Mention
from app.models.v1.access_condition import ConditionType

class AccessConditionBase(BaseModel):
    # Type of condition for access (e.g., age, education level)
    condition_type: ConditionType
    
    # Optional: Minimum education level ID required for access
    min_education_level_id: Optional[int] = None
    
    # Optional: Minimum mark (grade) required for access, should be between 0 and 20 with two decimal places
    min_mark: Optional[int] = Field(None, ge=0, le=20)
    
    # Optional: Minimum mention (academic distinction) required for access
    min_mention: Optional[Mention] = None
    
    # Optional: Minimum graduation year required for access, must be between 1900 and the current year
    min_graduation_year: Optional[int] = Field(None)
    @validator('min_graduation_year')
    def validate_min_graduation_year(cls, value):
        min_graduation_year = value
        if min_graduation_year is not None:
            try:
                min_graduation_year = int(min_graduation_year)  # Convert to integer
            except ValueError:
                raise ValueError("Min graduation year must be a valid integer.")
            
            if not (1900 <= min_graduation_year <= datetime.now().year):
                raise ValueError("Min graduation year must be between 1900 and the current year.")
            value = min_graduation_year  # Update the value after conversion
        return value
    
    # Optional: Maximum age limit for access, must be between 17 and 60
    max_age: Optional[int] = Field(None, ge=17, le=60)
    

class AccessConditionInput(AccessConditionBase):
    # Optional: A list of domain IDs that the access condition applies to
    domain_ids: Optional[List[int]] = None

    @validator('domain_ids')
    def check_domain_ids(cls, v):
        # Validate that all domain IDs are greater than zero
        if any(domain_id <= 0 for domain_id in v):
            raise ValueError("All domain IDs must be greater than zero")
        return v

class AccessCondition(AccessConditionBase):
    # Unique identifier for each access condition
    id: int

    created_by_id: Optional[int] = None
    
    # Timestamps for tracking the creation and last update of the access condition
    created_at: datetime
    updated_at: datetime
    
    # Optional: Education level associated with the access condition
    min_education_level: Optional[EducationLevel] = None
    
    # List of domains that the access condition applies to
    domains: List[Domain]

    class Config:
        # Enable ORM mode to allow compatibility with SQLAlchemy models
        from_attributes = True




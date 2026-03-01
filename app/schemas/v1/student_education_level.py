from pydantic import BaseModel, Field, condecimal, conint, validator, model_validator
from typing import List, Optional
from decimal import Decimal
from app.models.v1.student_education_level import Mention, DiplomaStatus
from app.models.v1.student_filiere import Status
from datetime import datetime
from app.schemas.v1.education_level import EducationLevel
from app.schemas.v1.domain import Domain
from app.schemas.v1.country import Country
from app.schemas.v1.city import City
from app.models.v1.student_filiere import Status
from app.schemas.v1.user import User
from app.schemas.v1.student import Student
from fastapi import HTTPException

class StudentEducationLevelBase(BaseModel):
    # Name of the degree or education level
    name: str = Field(..., min_length=3)
    
    # Foreign key for education level
    education_level_id: int = Field(..., gt=0)
    
    # Foreign key for domain of study
    domain_id: int = Field(..., gt=0)
    
    # Foreign key for country
    country_id: int = Field(..., gt=0)
    
    # Foreign key for city
    city_id: int = Field(..., gt=0)
    
    # Name of the school where the education was obtained
    school: str = Field(..., min_length=3)
    
    # Specialization field (new field)
    specialization: Optional[str] = Field(None, min_length=2)
    
    # Is it the current education level?
    is_current: bool = Field(...)

    # status of diploma
    diploma_status: Optional[DiplomaStatus] = None
    
    # Marks obtained by the student
    mark: Optional[Decimal] = Field(..., gt=0, le=100, decimal_places=2)

    # Total possible marks
    total_marks: Optional [Decimal] = Field(..., gt=0)
    
    # Year of graduation
    graduation_year: Optional [Decimal] = Field(...)

    # @validator('graduation_year')
    # def validate_graduation_year(cls, value):
    #     graduation_year = value
    #     if graduation_year is not None:
    #         try:
    #             graduation_year = int(graduation_year)  # Convert to integer
    #         except ValueError:
    #             raise ValueError("Graduation year must be a valid integer.")
            
    #         if not (1900 <= graduation_year <= datetime.now().year):
    #             raise ValueError("Graduation year must be between 1900 and the current year.")
    #         value = graduation_year  # Update the value after conversion
    #     return value

class StudentEducationLevelInput(StudentEducationLevelBase):
    # Input model for student education level data, inherits from StudentEducationLevelBase.
    pass

class StudentEducationLevelByAdminInput(StudentEducationLevelBase):
    # Input model for student education level data, inherits from StudentEducationLevelBase.
    
    # Foreign key for student
    student_id: int = Field(..., gt=0)

# Input model for updating the status of a student's education level.
class StudentEducationLevelStatusInput(BaseModel):
    status: Status # The current validation status of the student's education level.

# Full model representing a student's education level, including additional metadata.
class StudentEducationLevel(StudentEducationLevelBase):
    # Unique identifier for the record
    id: int
    
    mention: Optional[Mention] = None
    
    student_id: int = Field(..., gt=0)
    
    # The education level achieved by the student
    education_level: EducationLevel
    
    student:Student
    
    # The domain or field of study
    domain: Domain
    
    # The country where the education level was achieved
    country: Country
    
    # The city where the education level was achieved
    city: City
    
    # The school where the education was achieved (new field)
    school: str = Field(..., min_length=3)

    # The specialization within the education level (new field)
    specialization: Optional[str] = None

    # Is it the current education level?
    is_current: bool
        
    # ID of the user who validated the record
    validated_by_id: Optional[int] = None
    
    # The validation status of the education level
    status: Status
    
    # Timestamp for when the record was created
    created_at: datetime
    
    # Timestamp for when the record was last updated
    updated_at: datetime
    
    # The user who validated the education level, if applicable
    validated_by: Optional[User] = None

    class Config:
        from_attributes = True


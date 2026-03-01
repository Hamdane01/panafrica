from pydantic import BaseModel,Field,validator
from datetime import datetime,date
from app.schemas.v1.student_session import StudentSession
from app.schemas.v1.certificate import Certificate
from app.schemas.v1.student import Student
from typing import List, Optional
from enum import Enum
from app.models.v1.student import Gender
from app.schemas.v1.school_site import SchoolSite
import re

#Enum to define sorting fields for student and school site data.
class SortBy(str, Enum):
    student = "student"
    gender = "gender"
    country = "country"
    nationality = "nationality"
    city = "city"
    school_site= "school_site"
    filiere = "filiere"
    domain = "domain"
    training_level = "training_level"
    certificate = "certificate"

class StudentCertificateBase(BaseModel):  
    
    # Foreign key for certificate
    certificate_id: int = Field(..., gt=0)
    
    remarks: Optional[str] = Field(
        None, description="Remark of the student certificate."
    )    
    
    
#Input model for student certificate data, inherits from StudentCertificateBase.
class StudentCertificateInput(StudentCertificateBase):

    
    # Foreign key for student session
    student_session_ids: Optional[List[int]] = [] #List of student session IDs associated with the student, must contain valid IDs greater than 0.
    @validator('student_session_ids')
    def check_student_session_ids(cls, v):

        #Validates the student_session_ids list to ensure it is not empty and that all IDs are greater than 0.
        if not v:
            raise ValueError("The student list cannot be empty")
        if any(student_session_id <= 0 for student_session_id in v):
            raise ValueError("All student session IDs must be greater than zero")
        return v


#Input model for searching student-certificate relationships with various filter options.
class SearchStudentCertificatesInput(BaseModel):
    
    search: Optional[str] = Field(default='', description="Text-based search query.")
    student_id: Optional[int] = Field(default=None, description="Filter by student ID.")
    gender: Optional[Gender] = Field(default=None, description="Filter by student gender.")
    country_id: Optional[int] = Field(default=None, description="Filter by country ID.")
    nationality_id: Optional[int] = Field(default=None, description="Filter by nationality ID.")
    city_id: Optional[int] = Field(default=None, description="Filter by city ID.")
    school_site_id: Optional[int] = Field(default=None, description="Filter by school site ID.")
    filiere_id: Optional[int] = Field(default=None, description="Filter by filiere ID.")
    domain_id: Optional[int] = Field(default=None, description="Filter by domain ID.")
    training_level_id: Optional[int] = Field(default=None, description="Filter by training level ID.")
    certificate_id: Optional[int] = Field(default=None, description="ID of the certificate.")
    sort_by: SortBy = Field(default=SortBy.student, description="Field to sort results by.")
    order: str = Field(default='asc', description="Sort order: 'asc' for ascending or 'desc' for descending.")

class CodeVerificationRequest(BaseModel):  
    
    code: str
    


# Full model representing a student's certificate, including additional metadata.
class StudentCertificate(StudentCertificateBase):
    # Unique identifier for the record
    id: int

    # The date the certificate was issued.
    issue_date :date

    # Unique number for the certificate.
    certificate_number:str
    
    # The associated student session.
    student_session: StudentSession

    # The associated student
    student:Optional[Student]=None

    #The associated certificate type.
    certificate: Optional[Certificate]=None

    #The associated SchoolSite
    school_site: SchoolSite
    
    # Timestamp for when the record was created
    created_at: datetime
    
    # Timestamp for when the record was last updated
    updated_at: datetime

    class Config:
        from_attributes = True

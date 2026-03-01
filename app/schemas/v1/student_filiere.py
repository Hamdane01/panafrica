from pydantic import BaseModel,Field, validator
from app.models.v1.student_filiere import ApplicationStatus
from app.models.v1.student_filiere import Etat
from app.models.v1.student import Gender
from datetime import  datetime
from app.schemas.v1.user import User
from app.schemas.v1.filiere import Filiere
from app.schemas.v1.school_site import SchoolSite
from app.schemas.v1.student import Student
from app.schemas.v1.student import Student
from app.schemas.v1.motif import Motif
from typing import List, Optional
from enum import Enum

#Enum to define sorting fields for student and school site data.
class SortBy(str, Enum):
    student = "student"
    gender = "gender"
    country = "country"
    nationality = "nationality"
    city = "city"
    school_site = "school_site"
    filiere = "filiere"
    domain = "domain"
    training_level = "training_level"
    status = "status"
    etat = "etat"
    validated_by = "validated_by"

class StudentFiliereBase(BaseModel):

    #Base model representing the essential attributes for the student-filiere relationship.

    #The ID of the student session, must be greater than 0.
    student_id: int  = Field(..., gt=0) 
    

class StudentFiliereInput(BaseModel):
    # Input model for creating or updating a student-filiere relationship.

    school_site_id: int  = Field(..., gt=0) #The ID of the school site, must be greater than 0.
    filiere_ids: Optional[List[int]] = [] #List of filiere IDs associated with the student, must contain valid IDs greater than 0.
    @validator('filiere_ids')
    def check_filiere_ids(cls, v):

        #Validates the filiere_ids list to ensure it is not empty and that all IDs are greater than 0.
        if not v:
            raise ValueError("The Filiere list cannot be empty")
        if any(filiere_id <= 0 for filiere_id in v):
            raise ValueError("All Filiere IDs must be greater than zero")
        return v


# Model for updating the status of a student-filiere relationship with motif_id
class StudentFiliereStatusInput(BaseModel):
    status: ApplicationStatus  # The status of the student-filiere relationship
    invalidation_reason: Optional[str] = None  # Optional field for the reason of invalidation
    motif_id: Optional[int] = None  # Optional field for the motif ID (reason code)
    rejection_reason: Optional[str] = None  # Optional field for the reason of rejection
    receipt_number: Optional[str] = None



#Model for updating the etat of a student-filiere relationship.
class StudentFiliereEtatInput(BaseModel):

    etat: Etat # Assuming Etat is defined elsewhere
    rejection_reason: Optional[str] = None

# Model for deleting one or more student-filiere relationships.
class DeleteStudentFiliereInput(BaseModel):
    ids: List[int]  #List of IDs representing the student-filiere relationships to be deleted.

#Input model for searching student-filiere relationships with various filter options.
class SearchStudentFilieresInput(BaseModel):
    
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
    status: Optional[ApplicationStatus] = Field(default="", description="Filter by relationship status.")
    etat: Optional[Etat] = Field(default="", description="Filter by relationship etat.")
    validated_by_id: Optional[int] = Field(default=None, description="ID of the validator.")
    sort_by: SortBy = Field(default=SortBy.student, description="Field to sort results by.")
    order: str = Field(default='asc', description="Sort order: 'asc' for ascending or 'desc' for descending.")


class StudentFiliere(StudentFiliereBase):

    id: int = Field(..., description="ID of the student-filiere relationship.")
    validated_by_id: Optional[int] = Field(default=None, description="ID of the user who validated the relationship.")
    status: ApplicationStatus = Field(..., description="Status of the student-filiere relationship.")
    #etat: Etat = Field(..., description="Etat of the student-filiere relationship.")
    filiere_school_site_session_id:Optional[int] = Field(default=None, description="ID of the filiere_school_site_session.")
    rejection_reason: Optional[str] = Field(default="", description="Rejection reason of the student-filiere.")
    invalidation_reason: Optional[str] = Field(default="", description="Invalidation reason of the student-filiere.")
    created_at: datetime = Field(..., description="Timestamp when the relationship was created.")
    updated_at: datetime = Field(..., description="Timestamp when the relationship was last updated.")
    validated_by: Optional[User] = Field(default=None, description="User who validated the relationship.")
    filiere: Optional[Filiere] = Field(default=None, description="Filiere associated with the student.")
    school_site: Optional[SchoolSite] = Field(default=None, description="School Site associated with the student.")
    student: Optional[Student] = Field(default=None, description="Student associated with the filiere.")
    motif: Optional[Motif] = Field(default=None, description="Motif of rejected")


    class Config:
        from_attributes = True

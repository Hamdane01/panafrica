from pydantic import BaseModel, Field,validator, PositiveInt, condecimal
from app.schemas.v1.access_condition import AccessCondition
from app.schemas.v1.session import Session
from app.schemas.v1.diploma_type import DiplomaType
from app.schemas.v1.school_site import SchoolSite
from app.schemas.v1.filiere import Filiere, Type
from app.schemas.v1.student_filiere import StudentFiliere
from typing import List,TYPE_CHECKING,Optional
from datetime import date
from app.models.v1.filiere import TrainingType

class FiliereSchoolSiteSessionBase(BaseModel):
    # The ID of the filiere (program/course), must be a positive integer
    filiere_id: int = Field(..., gt=0)

class FiliereSchoolSiteSessionInput(FiliereSchoolSiteSessionBase):
    
    
    training_type: Optional[TrainingType] = Field(None, description="Type of training related to the filiere")
    
    is_double_diploma : Optional[bool] = Field(False, description="Double diploma marker")
    
    double_diploma_partner : Optional[str] = Field(None, description="Partner institution")
    
    is_concours_enabled : Optional[bool] = Field(False, description="Competition enabled or not")
    
    date_concours : Optional[date] = Field(None, description="Updated date councours")
    
    diploma_type_id : Optional[int] = Field(None, gt=0, description="Updated Diploma Diploma")

    start_date: date = Field(..., description="Updated start date of registration in the program")   
   
    available_seats: Optional[int] = Field(None, gt=0, description="Updated number of available seats")

    tuition_fee: Optional[int] = Field(None, description="Updated tuition fee")
    
    admission_deadline: date = Field(..., description="Updated last date to apply for the program")

    # List of school site IDs to be associated with this filiere session, must be positive integers
    school_site_ids: Optional[List[int]] = []

    @validator('school_site_ids')
    def check_school_site_ids(cls, v):
        #Validator to ensure the list of school site IDs is not empty and all IDs are positive integers.
        
        if not v:
            raise ValueError("The school site list cannot be empty")
        if any(school_site_id <= 0 for school_site_id in v):
            raise ValueError("All school site IDs must be greater than zero")
        return v

    # List of access condition IDs for the session, must be positive integers
    access_condition_ids: Optional[List[int]] = []

    @validator('access_condition_ids')
    def check_access_condition_ids(cls, v):
        
        #Validator to ensure the list of access condition IDs is not empty and all IDs are positive integers.
        
        if not v:
            raise ValueError("Access condition cannot be empty")
        if any(access_condition_id <= 0 for access_condition_id in v):
            raise ValueError("All Access condition IDs must be greater than zero")
        return v
    
class FiliereSchoolSiteSessionUpdate(BaseModel):

    # The ID of the Filiere School Site Session, must be a positive integer
    id: int = Field(..., gt=0)
    
    training_type: TrainingType = Field(..., description="Type of training related to the filiere")
    
    is_double_diploma : Optional[bool] = Field(False, description="Double diploma marker")
    
    double_diploma_partner : Optional[str] = Field(None, description="Partner institution")
    
    is_concours_enabled : Optional[bool] = Field(False, description="Competition enabled or not")
    
    date_concours : Optional[date] = Field(None, description="Updated date councours")
    
    diploma_type_id : int = Field(..., gt=0, description="Updated Diploma Diploma")

    start_date: date = Field(..., description="Updated start date of registration in the program")   

    available_seats: Optional[PositiveInt] = Field(None, description="Updated number of available seats")

    tuition_fee: Optional[int] = Field(None, description="Updated tuition fee")
    
    admission_deadline: date = Field(..., description="Updated last date to apply for the program")

    # List of access condition IDs for the session, must be positive integers
    access_condition_ids: Optional[List[int]] = []

class FiliereSchoolSiteSession(FiliereSchoolSiteSessionBase):
    # Unique identifier for the Filiere School Site Session
    id: int
    # ID of the school site associated 
    school_site_id: int
    # ID of the session associated 
    session_id: int
    # Optional: School Site name (populated during query operations)
    #school_site_name: Optional[str] = None
    
    school_site: Optional[SchoolSite] = None
    
    filiere: Optional[Filiere] = None
    
    training_type: Optional[TrainingType] = Field(None, description="Type of training related to the filiere")
    
    is_double_diploma : Optional[bool] = Field(False, description="Double diploma marker")
    
    double_diploma_partner : Optional[str] = Field(None, description="Partner institution")
    
    is_concours_enabled : Optional[bool] = Field(False, description="Competition enabled or not")
    
    date_concours : Optional[date] = Field(None, description="Updated date councours")
    
    diploma_type_id : Optional[int] = Field(None, gt=0, description="Updated Diploma Diploma")

    start_date: Optional[date] = Field(None, description="Updated start date of registration in the program")   

    available_seats: Optional[int] = Field(None, gt=0, description="Updated number of available seats")

    tuition_fee: Optional[int] = Field(None, description="Updated tuition fee")
    
    admission_deadline: Optional[date] = Field(None, description="Updated last date to apply for the program")
    
    # Indicates if the school site is currently active, defaulting to True
    is_active: Optional[bool] = True
    
    # Session details associated with the filiere
    session: Session
    # List of access conditions that apply to the filiere session
    access_conditions: List[AccessCondition]
    
    diploma_type:Optional[DiplomaType] = None
    
    student_filieres:List[StudentFiliere]

    class Config:
        from_attributes = True


class SearchFiliereSchoolSitesInput(BaseModel):
    # Optional search term to filter filiere school sites by filiere name, available_seats
    search: Optional[str] = ''
    
    # ID of the school site associated with the filiere school site
    school_site_id: Optional[int] = None
    
    # ID of the filiere associated with the filiere school site
    filiere_id: Optional[int] = None
    
    # Type of training related to the filiere school site
    training_type: Optional[TrainingType] = None
    
    # ID of the Diploma type related to the filiere school site
    diploma_type_id: Optional[int] = None
    
    # Type of the filiere
    type: Optional[Type] = None
    
    # ID of the country related to the filiere
    country_id: Optional[int] = None
    
    # ID of the city related to the filiere
    city_id: Optional[int] = None
    
    # ID of the school related to the filiere
    school_id: Optional[int] = None
    
    # Duration of the formation related to the filiere
    formation_duration: Optional[int] = None
    
    # ID of the domain related to the filiere
    domain_id: Optional[int] = None
    
    # ID of the training level related to the filiere
    training_level_id: Optional[int] = None
    
    # Minimum education level required for the filiere
    min_education_level: Optional[int] = None

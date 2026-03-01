from pydantic import BaseModel,Field,validator
from datetime import datetime
from typing import List,Optional,TYPE_CHECKING
from app.schemas.v1.training_level import TrainingLevel
from app.schemas.v1.city import City
from app.schemas.v1.user import User
from app.schemas.v1.domain import Domain
from app.schemas.v1.access_condition import AccessCondition
#from app.schemas.v1.filiere_school_site_session import FiliereSchoolSiteSession
from app.models.v1.filiere import TrainingType
from app.models.v1.school import Type
from datetime import date


class FiliereBase(BaseModel):
    # The name of the filiere (course/program), must be at least 3 characters long
    name: str = Field(..., min_length=3)
    
    # The code representing the filiere, must be at least 2 characters long
    code: str = Field(..., min_length=1)
    
    # The type of training for the filiere, using an enumeration
    training_type: TrainingType
    
    # Duration of the formation in years, must be greater than 0 and cannot exceed 5
    formation_duration: int

    @validator('formation_duration')
    def validate_formation_duration(cls, value):
        """
        Validator to ensure that the formation duration is between 1 and 5 years.
        
        """
        if value <= 0:
            raise ValueError('Formation duration must be greater than 0 years.')
        if value > 5:
            raise ValueError('Formation duration cannot exceed 5 years.')
        return value
    
    # ID of the domain the filiere belongs to, must be a positive integer
    domain_id: int = Field(..., gt=0)
    
    # ID of the training level associated with the filiere, must be a positive integer
    training_level_id: int = Field(..., gt=0)

class FiliereInput(FiliereBase):
    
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

    # Optional list of school site IDs associated with this filiere
    school_site_ids: Optional[List[int]] = []
    
    # Optional list of access condition IDs for the filiere
    access_condition_ids: Optional[List[int]] = []

class SearchFilieresInput(BaseModel):
    # Optional search term to filter filieres by name or code
    search: Optional[str] = ''
    
    # ID of the school site associated with the filiere
    school_site_id: Optional[int] = None
    
    # Type of the filiere
    type: Optional[Type] = None
    
    # ID of the country related to the filiere
    country_id: Optional[int] = None
    
    # ID of the city related to the filiere
    city_id: Optional[int] = None
    
    # ID of the school related to the filiere
    school_id: Optional[int] = None
    
    # Type of training related to the filiere
    training_type: Optional[TrainingType] = None
    
    # Duration of the formation related to the filiere
    formation_duration: Optional[int] = None
    
    # ID of the domain related to the filiere
    domain_id: Optional[int] = None
    
    # ID of the training level related to the filiere
    training_level_id: Optional[int] = None
    
    # Minimum education level required for the filiere
    min_education_level: Optional[int] = None

class Filiere(FiliereBase):
    # Unique identifier for the filiere
    id: int
    
    # ID of the user who created this filiere (optional)
    created_by_id: Optional[int] = None
    
    # Timestamp of when the filiere was created
    created_at: datetime
    
    # Timestamp of when the filiere was last updated
    updated_at: datetime
    
    # Optional user object representing who created the filiere
    created_by: Optional[User] = None
    
    # Domain associated with the filiere
    domain: Domain
    
    # Training level associated with the filiere
    training_level: TrainingLevel
    
    # Optional list of FiliereSchoolSiteSession associated with the filiere
    #filiere_school_site_sessions: Optional[List[FiliereSchoolSiteSession]] = None

    class Config:
        # Configures the model to work with ORM
        from_attributes = True
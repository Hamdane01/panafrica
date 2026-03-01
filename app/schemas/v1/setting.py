from pydantic import BaseModel,Field,EmailStr
from datetime import datetime
from app.schemas.v1.session import Session
from typing import Optional

class SettingBase(BaseModel):
   # The company name, must have at least 3 characters
    company_name: str = Field(..., min_length=3)
    
    # The email of the company in a valid format
    email: EmailStr
    
    # The phone number in international format (E.164)
    phone: str = Field(..., pattern=r"^\+?[1-9][0-9]{7,14}$")
    
    # Optional company address
    address: Optional[str] = None
    
    # Foreign key to the session, must be greater than 0
    session_id: int = Field(..., gt=0)
    
    #Indicates if an interview is required for the application process.
    interview_required: Optional[bool]=False
    
    # Maximum number of registration requests
    maximum_request_number:int= Field(5, gt=0)
    
    # Student's final response deadline (in days)
    student_response_deadline: int = Field(7, gt=0)
    
    # Institution validation deadline (in days)
    institution_validation_deadline: int = Field(14, gt=0)

class SettingInput(SettingBase):
    #Input model for creating or updating settings, inherits from SettingBase.
    pass

class Setting(SettingBase):
    # Unique identifier for the setting
    id: int
    
    # Optional path to the company's logo
    logo: Optional[str] = None
    
    # Timestamp for when the setting was created
    created_at: datetime
    
    # Timestamp for when the setting was last updated
    updated_at: datetime
    
    # Associated session object
    session: Session
    
    class Config:
        from_attributes = True

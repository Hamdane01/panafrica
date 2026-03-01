from pydantic import BaseModel,Field
from app.schemas.v1.session import Session
from app.schemas.v1.filiere import Filiere
from app.schemas.v1.school_site import SchoolSite
from typing import List, Optional
from datetime import date, datetime

#Base model for student-session relationships.
class StudentSessionBase(BaseModel):

    student_id: int = Field(..., gt=0, description="ID of the student, must be greater than 0.")
    session_id: int = Field(..., gt=0, description="ID of the session, must be greater than 0.")
    filiere_id: Optional[int] = Field(default=None, description="ID of the filiere, if applicable.")

class StudentSessionInput(StudentSessionBase):
    """
    Input model for creating or updating student-session relationships.
    Inherits all fields from `StudentSessionBase`.
    """
    pass

class StudentSession(StudentSessionBase):
    
    id: int = Field(..., description="ID of the student-session relationship.")
    session: Session = Field(..., description="The session details.")
    filiere: Optional[Filiere] = Field(default=None, description="The filiere details, if applicable.")
    school_site: Optional[SchoolSite] = Field(default=None, description="The school details, if applicable.")
    receipt_number: Optional[str] = Field(default=None, description="The receipt number.")
    payment_receipt : Optional[str] = Field(default=None, description="The payment receipt.")
    
    created_at: datetime = Field(..., description="The timestamp when the student was created.")
    updated_at: datetime = Field(..., description="The timestamp when the student was last updated.")

    class Config:
        from_attributes = True

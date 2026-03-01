from pydantic import BaseModel, Field
from datetime import datetime
from app.models.v1.interview import *
from app.schemas.v1.student import *
from app.schemas.v1.session import *


class InterviewBase(BaseModel):
    #student_id: int = Field(..., gt=0, description="Student ID must be positive")
    scheduled_time:datetime = Field(..., description="Date time of interview should be a valid datetime")
    status: Optional[InterviewStatus] = Field(InterviewStatus.scheduled, description="Enum defining the interview status, e.g., pending, scheduled, completed.")

class InterviewInput(InterviewBase):
    """
    Schema for validating input when creating a new Interview entry.
    
    """
    pass

class Interview(InterviewBase):
    """
    Schema for returning interview details in a response.
    """
    id: int
    student_id:int
    session_id:int
    scheduled_by_id:Optional[int]=None
    student:Student
    session:Session
    scheduled_by:Optional[User]=None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
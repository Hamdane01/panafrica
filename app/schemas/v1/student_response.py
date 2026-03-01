from pydantic import BaseModel, HttpUrl, Field
from datetime import datetime
from typing import Optional

class StudentResponseInput(BaseModel):
    """
    Schema for submitting a student's response to an information request.

    Attributes:
    - information_request_id (int): The ID of the information request (must be positive).
    - response_text (Optional[str]): The response message (if provided, must be between 5 and 1000 characters).
    - document_url (Optional[HttpUrl]): A URL linking to the document (if applicable).
    """
    information_request_id: int = Field(..., gt=0, description="Information request ID must be a positive integer.")
    response_text: Optional[str] = Field(None, min_length=5, max_length=1000, description="Response text must be between 5 and 1000 characters.")
    document_url: Optional[str] = Field(None, description="URL of the uploaded document.")

class StudentResponse(StudentResponseInput):
    """
    Schema for returning a student's response to an information request.

    Attributes:
    - id (int): Unique identifier of the response (must be positive).
    - student_id (int): The ID of the student responding (must be positive).
    - submitted_at (datetime): Timestamp when the response was submitted.
    - information_request (InformationRequest): The associated information request details.
    - created_at (datetime): Timestamp when the response record was created.
    - updated_at (datetime): Timestamp when the response record was last updated.
    """
    id: int = Field(..., gt=0, description="Response ID must be a positive integer.")
    student_id: int = Field(..., gt=0, description="Student ID must be a positive integer.")
    submitted_at: datetime
    #information_request: InformationRequest
    created_at: datetime
    updated_at: datetime

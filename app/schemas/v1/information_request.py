from pydantic import BaseModel, Field
from datetime import datetime
from typing import List
from enum import Enum
from app.models.v1.information_request import InformationRequestType, InformationRequestStatus
from app.schemas.v1.student_filiere import StudentFiliere
from app.schemas.v1.student_response import StudentResponse

class InformationRequestInput(BaseModel):
    """
    Schema for creating an information request.

    Attributes:
    - student_filiere_id (int): ID of the registration request submitting the request (must be positive).
    - type (InformationRequestType): Type of request (INFORMATION or DOCUMENT).
    - description (str): Detailed description of the request (min length: 10, max length: 500).
    - document_required (bool): Specifies whether a document is required.
    - request_text (str): The actual request text (min length: 5, max length: 255).
    """
    student_filiere_id: int = Field(..., gt=0, description="Registration Request ID must be a positive integer.")
    type: InformationRequestType
    request_text: str = Field(..., min_length=5, max_length=255, description="Request text must be between 5 and 255 characters.")

class InformationRequestStatusUpdate(BaseModel):
    new_status: InformationRequestStatus
    
class InformationRequest(InformationRequestInput):
    """
    Schema for responding with information about an existing request.

    Attributes:
    - id (int): Unique identifier of the request (must be positive).
    - status (InformationRequestStatus): Current status of the request.
    - student (Student): The student associated with the request.
    - responses (List[StudentResponse]): List of responses linked to the request.
    - created_at (datetime): Timestamp when the request was created.
    - updated_at (datetime): Timestamp when the request was last updated.
    """
    id: int = Field(..., gt=0, description="Request ID must be a positive integer.")
    status: InformationRequestStatus
    student_filiere: StudentFiliere
    responses: List[StudentResponse] = Field(default=[], description="List of responses associated with the request.")
    created_at: datetime
    updated_at: datetime

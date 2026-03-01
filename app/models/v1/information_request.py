from sqlalchemy import Column, Integer, String, ForeignKey, Enum as SqlEnum, DateTime, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.utils.database import Base
from enum import Enum
class InformationRequestType(str, Enum):
    """
    Enumeration for the type of information request.

    - INFORMATION: General information request.
    - DOCUMENT: Request for a specific document.
    """
    INFORMATION = "Information"
    DOCUMENT = "Document"

class InformationRequestStatus(str, Enum):
    """
    Enumeration for possible statuses of an information request.

    - PENDING: The request is pending processing.
    - RESPONDED: A response has been provided.
    - NEEDS_MORE_INFO: The response is incomplete, additional information is required.
    - REJECTED: The request has been rejected.
    - CLOSED: The request is closed after a satisfactory response.
    """
    PENDING = "Pending"
    RESPONDED = "Responded"
    NEEDS_MORE_INFO = "Needs More Info"
    REJECTED = "Rejected"
    CLOSED = "Closed"

class InformationRequest(Base):
    """
    SQLAlchemy model for managing student information requests.

    Attributes:
    - id (int): Unique identifier for the request.
    - student_id (int): ID of the concerned student.
    - type (InformationRequestType): Type of the request (INFORMATION or DOCUMENT).
    - request_text (str): Text of the request.
    - description (str): Detailed description of the request.
    - document_required (bool): Indicates whether a document is required for this request.
    - status (InformationRequestStatus): Current status of the request.
    - created_at (datetime): Timestamp of when the request was created.
    - updated_at (datetime): Timestamp of the last update.
    - student filiere (relationship): Relationship with the  filiere model.
    - responses (relationship): List of responses associated with this request.
    """
    
    __tablename__ = "information_requests"

    id = Column(Integer, primary_key=True, index=True)
    student_filiere_id = Column(Integer, ForeignKey("student_filieres.id"), nullable=False)
    type = Column(SqlEnum(InformationRequestType), nullable=False)  # Type of request
    request_text = Column(String, nullable=False)
    status = Column(SqlEnum(InformationRequestStatus), default=InformationRequestStatus.PENDING)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    student_filiere = relationship("StudentFiliere", back_populates="information_requests")
    responses = relationship("StudentResponse", back_populates="information_request")

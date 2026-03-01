from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.utils.database import Base

class StudentResponse(Base):
    """
    SQLAlchemy model to store student responses to information requests.

    Attributes:
    - id (int): Unique identifier for the response.
    - information_request_id (int): Reference to the associated information request.
    - student_id (int): Reference to the student submitting the response.
    - response_text (str, optional): Text response provided by the student.
    - document_url (str, optional): URL of the document submitted by the student.
    - submitted_at (datetime): Timestamp of when the response was submitted.
    - created_at (datetime): Timestamp of when the record was created.
    - updated_at (datetime): Timestamp of the last update.
    - information_request (relationship): Relationship with the `InformationRequest` model.
    """
    
    __tablename__ = "student_responses"

    id = Column(Integer, primary_key=True, index=True)
    information_request_id = Column(Integer, ForeignKey("information_requests.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    response_text = Column(String, nullable=True)  # Text response from the student
    document_url = Column(String, nullable=True)  # URL of the submitted document
    submitted_at = Column(DateTime, default=datetime.utcnow)  # Submission timestamp

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    information_request = relationship("InformationRequest", back_populates="responses")
    student = relationship("Student", back_populates="responses")


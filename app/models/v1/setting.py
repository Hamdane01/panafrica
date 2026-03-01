from sqlalchemy import Column, Integer, String, Boolean, DateTime
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.v1.session import *

class Setting(Base):
    __tablename__ = "settings"  # Name of the table in the database

    # Primary key for the Setting model
    id = Column(Integer, primary_key=True, index=True)

    # Name of the company (optional)
    company_name = Column(String(255), nullable=True)

    # Logo URL or file path (optional)
    logo = Column(String(255), nullable=True)

    # Unique email for the company
    email = Column(String(191), unique=True)

    # Unique phone number for the company
    phone = Column(String(191), unique=True)

    # Address of the company (optional)
    address = Column(String(255), nullable=True)
    
    # Interview Required
    interview_required = Column(Boolean, default=False)
    
    # Maximum number of registration requests
    maximum_request_number= Column(Integer, default=5)
    
    # Student's final response deadline (in days)
    student_response_deadline = Column(Integer, default=7)
    
    # Institution validation deadline (in days)
    institution_validation_deadline = Column(Integer, default=14)

    # Foreign key linking to the Session model
    session_id = Column(Integer, ForeignKey("sessions.id"))

    # Relationship to the Session model (each setting can be associated with a session)
    session = relationship("Session", back_populates="setting")

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now())  # Timestamp for when the record was created
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())  # Timestamp for when the record was last updated

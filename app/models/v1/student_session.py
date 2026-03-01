from sqlalchemy import Table, Column, Integer, ForeignKey, DateTime,Enum as SqlEnum
from app.utils.database import Base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from enum import Enum
from app.models.v1.session import Session
from app.models.v1.student_certificate import *

class Status(str, Enum):
    pending = "Pending"
    invalid = "Invalid"
    valid = "Valid"
    
class StudentSession(Base):
    __tablename__ = "student_sessions"

    # Unique identifier for each student session record
    id = Column(Integer, primary_key=True, index=True)
    
    # A unique number/code assigned to the payment receipt
    receipt_number = Column(String, nullable=True, comment="Unique identifier for the payment receipt")

    # Path or URL to the uploaded receipt file (PDF, image, etc.)
    payment_receipt = Column(String, nullable=True, comment="Uploaded file path or URL for the payment receipt")

    # Foreign key reference to the associated student
    student_id = Column(Integer, ForeignKey("students.id"))
    student = relationship("Student", back_populates="student_sessions")

    # Foreign key reference to the associated filiere
    filiere_id = Column(Integer, ForeignKey("filieres.id"))
    filiere = relationship("Filiere", back_populates="student_sessions")

    # Foreign key reference to the associated school site
    school_site_id = Column(Integer, ForeignKey("school_sites.id"))
    school_site = relationship("SchoolSite", back_populates="student_sessions")
    
    
    # Foreign key reference to the associated session
    session_id = Column(Integer, ForeignKey("sessions.id"))
    session = relationship("Session", back_populates="student_sessions")

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
   

    # Relationship to StudentCertificate for certificate generated for this student
    student_certificates = relationship("StudentCertificate", back_populates="student_session")


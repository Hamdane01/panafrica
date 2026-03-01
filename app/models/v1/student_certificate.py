from sqlalchemy import Column, Integer, String, Date, ForeignKey,DateTime,Text
from sqlalchemy.orm import relationship
from app.utils.database import Base
from sqlalchemy.sql import func
from app.models.v1.student_filiere import *
from enum import Enum


class StudentCertificate(Base):
    __tablename__ = "student_certificates"

    id = Column(Integer, primary_key=True, index=True) #Unique identifier for the certificate.
    student_session_id = Column(Integer, ForeignKey("student_sessions.id"), nullable=False) #Foreign key referencing the student's session
    certificate_id = Column(Integer, ForeignKey("certificates.id"), nullable=False) #Foreign key referencing the type of certificate.

    issue_date = Column(Date, nullable=False) # The date the certificate was issued.
    certificate_number = Column(String, unique=True, nullable=False) # Unique number for the certificate.
    remarks = Column(Text, nullable=True) # Additional remarks about the certificate.

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # Relationships
    student_session = relationship("StudentSession", back_populates="student_certificates")
    certificate = relationship("Certificate", back_populates="student_certificates")

    # One-to-One relationship to get the student details from the associated student session
    student = relationship(
        "Student",
        secondary="student_sessions",  # Link to the student_sessions table
        primaryjoin="StudentCertificate.student_session_id == StudentSession.id",
        secondaryjoin="StudentSession.student_id == Student.id",
        uselist=False,  # Ensures only one Student is returned
        viewonly=True    # Optional: if you don't want modifications
    )
    
    # One-to-One relationship to get the school site details from the associated student session
    school_site = relationship(
        "SchoolSite",
        secondary="student_sessions",  # Link to the student_sessions table
        primaryjoin="StudentCertificate.student_session_id == StudentSession.id",
        secondaryjoin="StudentSession.school_site_id == SchoolSite.id",
        uselist=False,  # Ensures only one School Site is returned
        viewonly=True    # Optional: if you don't want modifications
    )

    

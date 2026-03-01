from sqlalchemy import Table, Column, Integer, ForeignKey,String,DateTime,Enum as SqlEnum
from app.utils.database import Base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from enum import Enum
from app.models.v1.user import User
from app.models.v1.motif import Motif

class Status(str, Enum):
    pending = "Pending"
    invalid = "Invalid"
    valid = "Valid"

class Etat(str, Enum):
    request = "Request"
    final_choice = "Final Choice"
    interview_scheduled = "Interview Scheduled"
    interview_completed = "Interview Completed"
    approved = "Approved"
    rejected = "Rejected"  

class ApplicationStatus(str, Enum):
    pending = "Pending"
    validated ="Validated"
    invalidated = "Invalidated"
    awaiting_information = "Awaiting information"
    accepted = "Accepted"
    rejected = "Rejected"
    waitlisted = "Waitlisted"
    canceled = "Canceled"
    final_choice = "Final Choice"
    rejected_registration = "Rejected registration" 
    enrolled = "Enrolled"

class StudentFiliere(Base):
    __tablename__ = "student_filieres"

    # Unique identifier for each student filiere record
    id = Column(Integer, primary_key=True, index=True)

    # Foreign key reference to the associated student
    student_id = Column(Integer, ForeignKey("students.id"))
    student = relationship("Student", back_populates="student_filieres")

    # Foreign key reference to the associated filiere school site session
    filiere_school_site_session_id = Column(Integer, ForeignKey("filiere_school_site_sessions.id"))
    filiere_school_site_session = relationship("FiliereSchoolSiteSession", back_populates="student_filieres")

    # One-to-One relationship to get the filiere details from the associated filiere school site session
    filiere = relationship(
        "Filiere",
        secondary="filiere_school_site_sessions",  # Link to the filiere_school_site_sessions table
        primaryjoin="StudentFiliere.filiere_school_site_session_id == FiliereSchoolSiteSession.id",
        secondaryjoin="FiliereSchoolSiteSession.filiere_id == Filiere.id",
        uselist=False,  # Ensures only one Filiere is returned
        viewonly=True    # Optional: if you don't want modifications
    )

    # One-to-One relationship to get the school site details from the associated filiere school site session
    school_site = relationship(
        "SchoolSite",
        secondary="filiere_school_site_sessions",  # Link to the filiere_school_site_sessions table
        primaryjoin="StudentFiliere.filiere_school_site_session_id == FiliereSchoolSiteSession.id",
        secondaryjoin="FiliereSchoolSiteSession.school_site_id == SchoolSite.id",
        uselist=False,  # Ensures only one School Site is returned
        viewonly=True    # Optional: if you don't want modifications
    )

    # Foreign key reference to the user who updated this record
    updated_by_id = Column(Integer, ForeignKey("users.id"))  # Foreign key to the user who updated the record
    updated_by = relationship("User", foreign_keys=[updated_by_id], back_populates="updated_student_filieres")  # Specify the foreign key for 'updated_by'

    # Foreign key reference to the user who validated this record
    validated_by_id = Column(Integer, ForeignKey("users.id"))  # Foreign key to the user who validated the record
    validated_by = relationship("User", foreign_keys=[validated_by_id], back_populates="validated_student_filieres")  # Specify the foreign key for 'validated_by'

    validation_date = Column(DateTime, nullable=True)

    # Status of the student filiere record (Pending, Invalid, Valid)
    status = Column(SqlEnum(ApplicationStatus), default=ApplicationStatus.pending, nullable=False)

    # Etat of the student filiere record (Request, Approved, Rejected)
    #etat = Column(SqlEnum(Etat), default=Etat.request, nullable=False)

    # Reason for rejection (nullable, only used when etat is 'Rejected')
    rejection_reason = Column(String, nullable=True)
    
    # Reason for invalidation (nullable, only used when etat is 'Rejected')
    invalidation_reason = Column(String, nullable=True)
    
    motif_id = Column(Integer, ForeignKey('motifs.id'), nullable=True)  # Reference to the reason for invalidation
    motif = relationship("Motif", foreign_keys=[motif_id], back_populates="student_filieres")  # Specify the foreign key for 'motif'

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationship to the 'StudentDocumentProvided' model

    information_requests = relationship("InformationRequest", back_populates="student_filiere")
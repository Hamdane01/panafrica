from sqlalchemy import Table, Column, Integer, ForeignKey, String, DateTime, Enum as SqlEnum, Numeric, Float, Boolean
from app.utils.database import Base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from enum import Enum
from app.models.v1.education_level import EducationLevel
from app.models.v1.student import Student
from app.models.v1.student_filiere import Status
from datetime import datetime

class Mention(str, Enum):
    no_mention = "No Mention"
    passable = "Passable"
    Pretty_good = "Pretty Good"
    good = "Good"
    very_good = "Very Good"
    excellent = "Excellent"
    
    
    
    
class DiplomaStatus(str, Enum):
    private = "Private"
    public = "Public"
    accredited = "Accredited"
    recognized = "Recognized"
    non_accredited = "Non accredited"
    international = "International"
    state_approved = "State approved"


class StudentEducationLevel(Base):
    __tablename__ = "student_education_levels"  # Name of the table in the database

    # Primary key for the StudentEducationLevel model
    id = Column(Integer, primary_key=True, index=True)

    # Name of the education level
    name = Column(String(255), nullable=False)
   
    # Foreign key linking to the Student model
    student_id = Column(Integer, ForeignKey("students.id"))

    # Relationship to the Student model
    student = relationship("Student", back_populates="student_education_levels")

    # Foreign key linking to the EducationLevel model
    education_level_id = Column(Integer, ForeignKey("education_levels.id"))

    # Relationship to the EducationLevel model
    education_level = relationship("EducationLevel", back_populates="student_education_levels")

    # Foreign key linking to the Domain model
    domain_id = Column(Integer, ForeignKey("domains.id"))

    # Relationship to the Domain model
    domain = relationship("Domain", back_populates="student_education_levels")

    # Foreign key linking to the Country model
    country_id = Column(Integer, ForeignKey("countries.id"))

    # Relationship to the Country model
    country = relationship("Country", back_populates="student_education_levels")

    # Foreign key linking to the City model
    city_id = Column(Integer, ForeignKey("cities.id"))

    # Relationship to the City model
    city = relationship("City", back_populates="student_education_levels")
    
    # Name of the school or institution
    school = Column(String(255), nullable=True)  
    
    # Specialization field (new field)
    specialization = Column(String(255), nullable=True)
    
    # Is it the current education level?
    is_current = Column(Boolean, nullable=False, default=False)

    # Mention indicating the student's performance level (linked to an enumeration)
    mention = Column(SqlEnum(Mention), nullable=False)

    # Individual mark received by the student (optional)
    mark = Column(Numeric(5, 2), nullable=True)

    # Total marks obtained by the student (optional)
    total_marks = Column(Numeric(5, 2), nullable=True)
    
    # Status of the diploma
    diploma_status = Column(SqlEnum(DiplomaStatus), nullable=False, comment="Status of the diploma")

    # Year of graduation (optional)
    graduation_year = Column(Integer, nullable=True)

    # Foreign key linking to the User model for validation purposes
    validated_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Relationship to the User model (indicating who validated the education level)
    validated_by = relationship("User", back_populates="student_education_levels")
    
    # Status of the education level entry (linked to a specific enumeration for status)
    status = Column(SqlEnum(Status), default=Status.pending, nullable=False)

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now())  # Timestamp for when the record was created
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())  # Timestamp for when the record was last updated
    
    # Relationship to the 'StudentDocumentProvided' model
    student_documents_provided = relationship('StudentDocumentProvided', back_populates='student_education_level')  # Connects to StudentDocumentProvided
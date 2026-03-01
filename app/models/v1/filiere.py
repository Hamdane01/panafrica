from sqlalchemy import Column, Integer, String, Boolean,ForeignKey, DateTime,Enum as SqlEnum
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.v1.student_session import *
from app.models.v1.student_filiere import *
from app.models.v1.filiere_school_site_access_condition import *
from app.models.v1.domain import *
from app.models.v1.access_condition import *
from enum import Enum

class TrainingType(str, Enum):
    in_person = "In-person"  # Represents in-person training type
    distance = "Distance"    # Represents distance learning training type
    hybrid ="Hybrid"

class Filiere(Base):
    __tablename__ = "filieres"  # Name of the table

    # Primary key for the Filiere
    id = Column(Integer, primary_key=True, index=True)

    # Name of the Filiere
    name = Column(String(255), nullable=False)

    # Code associated with the Filiere
    code = Column(String(255), nullable=False)

    # Type of training (In-person or Distance)
    training_type = Column(SqlEnum(TrainingType), default=TrainingType.in_person)  

    # Duration of the formation in hours or days
    formation_duration = Column(Integer, nullable=False)   

    # Foreign key to the User model (creator of the Filiere)
    created_by_id = Column(Integer, ForeignKey("users.id"))
    created_by = relationship("User", back_populates="created_filiere_by")  # Back-reference to the User model

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now())  # Timestamp for when the record was created
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())  # Timestamp for when the record was last updated

    # Foreign key to the Domain model
    domain_id = Column(Integer, ForeignKey("domains.id"))
    domain = relationship("Domain", back_populates="filieres", foreign_keys=[domain_id])  # Relationship to the Domain model

    # Foreign key to the TrainingLevel model
    training_level_id = Column(Integer, ForeignKey("training_level.id"))
    training_level = relationship("TrainingLevel", back_populates="filieres")  # Relationship to the TrainingLevel model

    # Relationship to the FiliereSchoolSiteSession model
    filiere_school_site_sessions = relationship('FiliereSchoolSiteSession', back_populates='filiere')  # Link to school site sessions

    # Relationship to the StudentSession model
    student_sessions = relationship('StudentSession', back_populates='filiere')  # Link to student sessions

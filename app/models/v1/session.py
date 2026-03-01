from sqlalchemy import Column, Integer, String, Boolean, DateTime
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.v1.student_session import *

class Session(Base):
    __tablename__ = "sessions"  # Name of the table in the database

    # Primary key for the Session model
    id = Column(Integer, primary_key=True, index=True)

    # Name of the session (non-nullable)
    name = Column(String(255), nullable=False)

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now())  # Timestamp for when the record was created
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())  # Timestamp for when the record was last updated

    # Relationship to the StudentSession model (students enrolled in this session)
    student_sessions = relationship('StudentSession', back_populates='session')

    # Relationship to the FiliereSchoolSiteSession model (sessions offered in a specific filiere)
    filiere_school_site_sessions = relationship('FiliereSchoolSiteSession', back_populates='session')

    # Relationship to the Setting model (configuration settings associated with this session)
    setting = relationship('Setting', back_populates='session')
    
    # Relationship to Interview (interviews in this session)
    interviews = relationship("Interview", back_populates="session")

    # Relationship to the Fee model (fees in this session)
    fees = relationship('Fee', back_populates='session')
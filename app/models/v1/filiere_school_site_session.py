from sqlalchemy import Float, Column, Integer, ForeignKey,DateTime
from app.utils.database import Base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.v1.filiere_school_site_access_condition import *
from app.models.v1.filiere import *
from app.models.v1.diploma_type import *

class FiliereSchoolSiteSession(Base):
    __tablename__ = "filiere_school_site_sessions"  # Name of the table

    # Primary key for the FiliereSchoolSiteSession
    id = Column(Integer, primary_key=True, index=True)
    
    training_type = Column(SqlEnum(TrainingType), default=TrainingType.in_person)  
    
    is_double_diploma = Column(Boolean, default=False) # Double diploma marker

    double_diploma_partner = Column(String, nullable=True) # Partner institution

    is_concours_enabled = Column(Boolean, default=False) # Competition enabled or not
    
    date_concours = Column(DateTime, nullable=True) # Competition date

    # Start date of the program
    start_date = Column(DateTime, nullable=True)

    # Number of seats available
    available_seats = Column(Integer, nullable=True)

    # Tuition fee for the program
    tuition_fee = Column(Float, nullable=True)

    # Admission deadline for the program
    admission_deadline = Column(DateTime, nullable=True)

    # Foreign key to the Filiere model
    filiere_id = Column(Integer, ForeignKey("filieres.id"))
    filiere = relationship(
        "Filiere",  # Related model
        foreign_keys=[filiere_id],  # Specify the foreign key used in this relationship
        back_populates="filiere_school_site_sessions"  # Corresponding back-reference in the Filiere model
    )

    # Foreign key to the School site model
    school_site_id = Column(Integer, ForeignKey("school_sites.id"))
    school_site = relationship(
        "SchoolSite",  # Related model
        back_populates="filiere_school_site_sessions"  # Corresponding back-reference in the School Site model
    )

    # Foreign key to the Session model
    session_id = Column(Integer, ForeignKey("sessions.id"))
    session = relationship(
        "Session",  # Related model
        back_populates="filiere_school_site_sessions"  # Corresponding back-reference in the Session model
    )
    
    # Foreign key to the DiplomaType model
    diploma_type_id = Column(Integer, ForeignKey("diploma_types.id"), nullable=True)
    diploma_type = relationship("DiplomaType", back_populates="filiere_school_site_sessions")


    # Many-to-many relationship with AccessCondition through the association table
    access_conditions = relationship(
        'AccessCondition',  # Related model
        secondary=filiere_school_site_access_conditions,  # Association table for the many-to-many relationship
        back_populates='filiere_school_sites'  # Corresponding back-reference in the AccessCondition model
    )

    # Relationship to the StudentFiliere model
    student_filieres = relationship(
        'StudentFiliere',  # Related model
        back_populates='filiere_school_site_session'  # Corresponding back-reference in the StudentFiliere model
    )
    
    # Indicates if the school SITE is currently active
    is_active = Column(Boolean, default=True)
    
    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now())  # Timestamp for when the record was created
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())  # Timestamp for when the record was last updated

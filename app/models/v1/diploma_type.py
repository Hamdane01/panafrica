from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

class DiplomaType(Base):
    __tablename__ = "diploma_types"  # Name of the table in the database

    # Primary key ID for the diploma type
    id = Column(Integer, primary_key=True, index=True)  # Unique identifier for each diploma type

    # Name of the diploma type (non-nullable and with a maximum length of 255 characters)
    name = Column(String(255), nullable=False)  # The diploma type name must be provided

    # Timestamp for when the diploma type record was created
    created_at = Column(DateTime, default=func.now())  # Automatically set to current time upon creation

    # Timestamp for when the diploma type record was last updated
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())  # Updates automatically on record modification
    
    
    # Relationship to the FiliereSchoolSiteSession model (sessions offered by this diploma type)
    filiere_school_site_sessions = relationship(
        "FiliereSchoolSiteSession",
        back_populates="diploma_type"
    )

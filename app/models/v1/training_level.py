from sqlalchemy import Column, Integer, String, Boolean, DateTime,ForeignKey
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.v1.school_site_training_level import school_site_training_level

class TrainingLevel(Base):
    __tablename__ = "training_level"

    # Unique identifier for each training level
    id = Column(Integer, primary_key=True, index=True)

    # Name of the training level
    name = Column(String(255), nullable=False)

    # Order in which this training level is ranked
    order = Column(Integer, nullable=False)

    # Timestamps for when the record was created and last updated
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # Relationship to link the training level with associated school sites
    school_sites = relationship('SchoolSite', secondary=school_site_training_level, back_populates='training_levels')

    # Relationship to link the training level with associated filieres (study programs)
    filieres = relationship('Filiere', back_populates='training_level')

    # Foreign key to indicate the minimum education level required for this training level
    min_education_level_id = Column(Integer, ForeignKey("education_levels.id"))
    
    # Relationship to the minimum education level required for this training level
    min_education_level = relationship("EducationLevel", back_populates="training_levels")

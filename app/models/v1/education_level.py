from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum as SqlEnum
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from enum import Enum

# Enum class to define different levels of education
class Level(str, Enum):
    bac = "Bac"  # High school diploma
    bac_plus_1 = "Bac+1"  # One year after Bac
    bac_plus_2 = "Bac+2"  # Two years after Bac
    bac_plus_3 = "Bac+3"  # Three years after Bac (Bachelor's level)
    bac_plus_5 = "Bac+5"  # Five years after Bac (Master's level)

class EducationLevel(Base):
    __tablename__ = "education_levels"  # Name of the table in the database

    # Primary key ID for the education level
    id = Column(Integer, primary_key=True, index=True)  # Unique identifier for each education level

    # Name of the education level (non-nullable)
    name = Column(String(255), nullable=False)  # The education level name must be provided

    # Order of the education level in relation to others (non-nullable)
    order = Column(Integer, nullable=False)  # Specifies the order of education levels

    # Enum field representing the level of education
    level = Column(SqlEnum(Level), nullable=False)  # Must be one of the defined levels in the Level Enum

    # Timestamp for when the education level record was created
    created_at = Column(DateTime, default=func.now())  # Automatically set to current time upon creation

    # Timestamp for when the education level record was last updated
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())  # Updates automatically on record modification

    # Relationship to the 'StudentEducationLevel' model (an education level can be associated with multiple student education records)
    student_education_levels = relationship('StudentEducationLevel', back_populates='education_level')  # Connects to StudentEducationLevel

    # Relationship to the 'TrainingLevel' model (an education level can specify minimum training levels)
    training_levels = relationship('TrainingLevel', back_populates='min_education_level')  # Connects to TrainingLevel

    # Relationship to the 'AccessCondition' model (an education level can have associated access conditions)
    access_conditions = relationship('AccessCondition', back_populates='min_education_level')  # Connects to AccessCondition

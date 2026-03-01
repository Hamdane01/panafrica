from sqlalchemy import Column, Integer, String, DateTime, Enum as SqlEnum,Numeric,ForeignKey
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from enum import Enum
from app.models.v1.student_education_level import Mention
from app.models.v1.access_condition_domain import *
from app.models.v1.filiere_school_site_access_condition import *

# Enum to define different types of access conditions
class ConditionType(str, Enum):
    education_level = "Education Level"  # Condition related to a student's education level
    domain = "Domain"                    # Condition related to a specific domain of study
    mention = "Mention"                  # Condition related to the mention/grade achieved
    mark = "Mark"                        # Condition based on the student's marks/grades
    graduation_year = "Graduation year"  # Condition based on the graduation year
    age = "Age"                          # Condition based on the student's age

# AccessCondition model representing a set of conditions to grant access to certain educational programs
class AccessCondition(Base):
    __tablename__ = "access_conditions"# Name of the table in the database

    # Primary key ID for the access condition
    id = Column(Integer, primary_key=True, index=True)

    # The type of access condition (e.g., education level, domain, mention)
    condition_type = Column(SqlEnum(ConditionType), nullable=False)

    # Foreign key linking to the minimum required education level
    min_education_level_id = Column(Integer, ForeignKey("education_levels.id"))

    # Relationship to the 'EducationLevel' model
    min_education_level = relationship("EducationLevel", back_populates="access_conditions")

    # Minimum required mark for access (e.g., for 'Mark' condition)
    min_mark = Column(Numeric(5, 2), nullable=True)  # e.g., a minimum grade of 75.00

    # Minimum mention (grade or achievement) for access (e.g., 'Good', 'Excellent')
    min_mention = Column(SqlEnum(Mention), nullable=True)

    # Minimum graduation year (e.g., if access requires students to have graduated after a certain year)
    min_graduation_year = Column(Integer, nullable=True)

    # Maximum age limit for access (e.g., if access is restricted to younger students)
    max_age = Column(Integer, nullable=True)

    # Foreign key to the User model (creator of the Access Condition)
    created_by_id = Column(Integer, ForeignKey("users.id"))
    created_by = relationship("User", back_populates="created_access_condition_by")  # Back-reference to the User model

    # Timestamp for when the condition was created
    created_at = Column(DateTime, default=func.now())

    # Timestamp for when the condition was last updated
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # Many-to-many relationship with the 'Domain' model through the 'access_condition_domains' table
    domains = relationship('Domain', secondary=access_condition_domains, back_populates='access_conditions')

    # Many-to-many relationship with the 'FiliereSchoolSiteSession' model through the 'filiere_school_site_access_conditions' table
    filiere_school_sites = relationship('FiliereSchoolSiteSession', secondary=filiere_school_site_access_conditions, back_populates='access_conditions')

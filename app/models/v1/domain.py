from sqlalchemy import Column, Integer, String, Boolean, DateTime
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.v1.access_condition_domain import *

class Domain(Base):
    __tablename__ = "domains"  # Name of the table in the database

    # Primary key ID for the domain
    id = Column(Integer, primary_key=True, index=True)  # Unique identifier for each domain

    # Name of the domain (non-nullable and with a maximum length of 255 characters)
    name = Column(String(255), nullable=False)  # The domain name must be provided

    # Timestamp for when the domain record was created
    created_at = Column(DateTime, default=func.now())  # Automatically set to current time upon creation

    # Timestamp for when the domain record was last updated
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())  # Updates automatically on record modification

    # Relationship to the 'Filiere' model (a domain can have multiple filieres)
    filieres = relationship('Filiere', back_populates='domain', foreign_keys='Filiere.domain_id')  # Connects to Filiere

    # Relationship to the 'StudentEducationLevel' model (a domain can have multiple education levels)
    student_education_levels = relationship('StudentEducationLevel', back_populates='domain')  # Connects to StudentEducationLevel

    # Relationship to the 'AccessCondition' model, many-to-many relationship
    access_conditions = relationship('AccessCondition', secondary=access_condition_domains, back_populates='domains')  # Connects to AccessCondition

from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Enum as SqlEnum,
    select,
    Float,
    Text,
)
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship, column_property
from app.models.v1.school_site_training_level import school_site_training_level
from sqlalchemy.ext.hybrid import hybrid_property
from app.models.v1.rating import Rating
from enum import Enum
from sqlalchemy import literal_column


class Type(str, Enum):
    private = "Private"  # Represents a private school
    public = "Public"  # Represents a public school


class School(Base):
    __tablename__ = "schools"  # Name of the table in the database

    # Primary key for the School model
    id = Column(Integer, primary_key=True, index=True)

    # Name of the school (non-nullable)
    name = Column(String(255), nullable=False)
    

    # Type of the school, either private or public (default: private)
    type = Column(SqlEnum(Type), default=Type.private)

    # Website URL for the school (nullable)
    website = Column(String(255), nullable=True)

    # Logo URL for the school (nullable)
    logo = Column(String(255), nullable=True)

    # Description of the school (nullable)
    description = Column(Text, nullable=True)

    # Year the school was established
    year_founded = Column(Integer, nullable=True)
    
    # Foreign key relationship to the Country model
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=True)
    country = relationship("Country", back_populates="schools")    
    
    # Foreign key relationship to the City model
    city_id = Column(Integer, ForeignKey("cities.id"), nullable=True)
    city = relationship("City", back_populates="schools")

    # Timestamps for record creation and updates
    created_at = Column(
        DateTime, default=func.now()
    )  # Timestamp for when the record was created
    
    updated_at = Column(
        DateTime, default=func.now(), onupdate=func.now()
    )  # Timestamp for when the record was last updated
    
    user = relationship("User", back_populates="school")
    
    # Relationship to the SchoolSite model
    school_sites = relationship("SchoolSite", back_populates="school", cascade="all, delete-orphan")

    admin_requests = relationship("SchoolAdminRegistrationRequest", back_populates="school")



from sqlalchemy import Column, Integer, String, Boolean, DateTime,ForeignKey
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

class Nationality(Base):
    __tablename__ = "nationalities"  # Name of the table

    # Primary key for the Nationality
    id = Column(Integer, primary_key=True, index=True)

    # Name of the nationality
    name = Column(String(255), nullable=False)

    # Indicates if the nationality is active (default is True)
    is_active = Column(Boolean, default=True)

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now())  # Timestamp for when the record was created
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())  # Timestamp for when the record was last updated

    # Relationship to the Student model (a nationality can have multiple students)
    students = relationship('Student', back_populates='nationality')

    # Foreign key to the Country model
    country_id = Column(Integer, ForeignKey("countries.id"))  # References the Country table
    country = relationship("Country", back_populates="nationalities")  # Relationship to the Country model

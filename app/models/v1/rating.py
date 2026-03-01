from sqlalchemy import Column, Integer, String, DateTime,ForeignKey,Float, Boolean
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship


class Rating(Base):
    __tablename__ = "ratings"

    id = Column(Integer, primary_key=True, index=True)
    rating = Column(Float, nullable=False)  # Rating can be between 1.0 and 5.0
    comment = Column(String(500), nullable=True)  # The content of the comment of rating
    # Indicates if the rating is currently active
    is_active = Column(Boolean, default=False)

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now())  # Timestamp for when the record was created
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())  # Timestamp for when the record was last updated

    # Foreign key and relationship to Student model
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    student = relationship("Student", back_populates="ratings")
    
    # Foreign key and relationship to School Site model
    school_site_id = Column(Integer, ForeignKey("school_sites.id"), nullable=True)
    school_site = relationship("SchoolSite", back_populates="ratings")


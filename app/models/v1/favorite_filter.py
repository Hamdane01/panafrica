from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.utils.database import Base

class FavoriteFilter(Base):
    __tablename__ = "favorite_filters"  # Changement du nom de la table

    id = Column(Integer, primary_key=True, index=True)

    # Nom du filtre (chaque filtre aura un nom unique)
    name = Column(String(255), nullable=False, unique=True)

    # Stockage des critères sous format JSON
    filter_data = Column(JSON, nullable=False)

    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    student = relationship("Student", back_populates="favorite_filters")
    
    # Timestamps
    created_at = Column(DateTime, default=func.now())  # Automatically set to current time upon creation

    # Timestamp for when the education level record was last updated
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now()) 

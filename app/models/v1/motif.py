from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

# Define the Motif model
class Motif(Base):
    __tablename__ = "motifs"  # Name of the table in the database

    # Primary key ID for the motif
    id = Column(Integer, primary_key=True, index=True)  # Unique identifier for each motif

    # Name of the motif (non-nullable and with a maximum length of 255 characters)
    name = Column(String(255), nullable=False, unique=True)  # The motif name must be provided and unique

    # Timestamp for when the motif record was created
    created_at = Column(DateTime, default=func.now())  # Automatically set to current time upon creation

    # Timestamp for when the motif record was last updated
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())  # Updates automatically on record modification
    
    # One-to-many relationship for student filieres
    student_filieres = relationship("StudentFiliere", back_populates="motif") 
       
    # Add this relationship to match the back_populates in StudentDocumentProvided
    student_documents_provided = relationship("StudentDocumentProvided", back_populates="rejection_reason")
    
    # One-to-many relationship for requests
    requests = relationship("Request", back_populates="motif") 


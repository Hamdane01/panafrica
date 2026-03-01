from sqlalchemy import Column, Integer, String, Boolean, DateTime
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.v1.student_document_provided import *

class DocumentToProvide(Base):
    __tablename__ = "documents_to_provide"  # Name of the table in the database

    # Primary key ID for the document
    id = Column(Integer, primary_key=True, index=True)  # Unique identifier for each document

    # Name of the document (non-nullable and with a maximum length of 255 characters)
    name = Column(String(255), nullable=False)  # Name of the document must be provided

    # Number of copies required for the document
    copies_number = Column(Integer, nullable=True)  # Optional field for number of copies
    
    # Short name for the document
    short_name = Column(String, nullable=True)  # Optional field for short name

    # Boolean field indicating if the document is required
    is_required = Column(Boolean, default=False)  # Defaults to False; indicates if document is mandatory

    # Timestamp for when the document record was created
    created_at = Column(DateTime, default=func.now())  # Automatically set to current time upon creation

    # Timestamp for when the document record was last updated
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())  # Updates automatically on record modification

    # Relationship to the 'StudentDocumentProvided' model
    student_documents_provided = relationship('StudentDocumentProvided', back_populates='document_provide')  # Connects to StudentDocumentProvided

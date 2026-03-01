from sqlalchemy import Column, Integer, String, Boolean, DateTime,Enum as SqlEnum,ForeignKey,Numeric
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from enum import Enum
from app.models.v1.document_to_provide import DocumentToProvide
from app.models.v1.student_filiere import Status

class DocumentType(str, Enum):
    physique = "Physique"  # Physical document
    online = "Online"      # Digital document

class StudentDocumentProvided(Base):
    __tablename__ = "student_documents_provided"  # Name of the table in the database

    # Primary key for the StudentDocumentProvided model
    id = Column(Integer, primary_key=True, index=True)

    # Type of document provided (linked to a specific enumeration)
    document_type = Column(SqlEnum(DocumentType), nullable=False)

    # Number of copies provided (optional)
    copies_number = Column(Numeric(5, 2), nullable=True)

    # Name of the file uploaded by the student (optional)
    filename = Column(String(255), nullable=True)

    # File path where the document is stored (optional)
    file_path = Column(String(255), nullable=True)

    # Foreign key linking to the Student model
    student_id = Column(Integer, ForeignKey("students.id"))

    # Relationship to the Student model (each document is associated with a student)
    student = relationship("Student", back_populates="student_documents_provided")

    # Foreign key linking to the DocumentToProvide model
    document_to_provide_id = Column(Integer, ForeignKey("documents_to_provide.id"))
    
    # Relationship to the DocumentToProvide model (indicating what document type is provided)
    document_provide = relationship("DocumentToProvide", back_populates="student_documents_provided")

    # Foreign key linking to the StudentEducationLevel model
    student_education_level_id = Column(Integer, ForeignKey("student_education_levels.id"))

    # Relationship to the StudentEducationLevel model (indicating what student educatio level )
    student_education_level = relationship("StudentEducationLevel", back_populates="student_documents_provided")

    # Foreign key linking to the User model for validation purposes
    validated_by_id = Column(Integer, ForeignKey("users.id"))

    # Relationship to the User model (indicating who validated the document)
    validated_by = relationship("User", back_populates="student_documents_provided")

    # Foreign key linking to the Motif model
    rejection_reason_id = Column(Integer, ForeignKey("motifs.id"), nullable=True)

    # Relationship to the Motif model (indicating rejection reason if any)
    rejection_reason = relationship("Motif", back_populates="student_documents_provided")

    # Status of the document (linked to a specific enumeration for status)
    status = Column(SqlEnum(Status), default=Status.pending, nullable=False)

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now())  # Timestamp for when the record was created
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())  # Timestamp for when the record was last updated

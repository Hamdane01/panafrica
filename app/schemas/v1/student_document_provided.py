from pydantic import BaseModel,condecimal,Field
from decimal import Decimal
from datetime import datetime
from typing import List,Optional
from app.models.v1.student_document_provided import DocumentType
from app.models.v1.student_education_level import DiplomaStatus, Mention
from app.schemas.v1.document_to_provide import DocumentToProvide
from app.schemas.v1.student_education_level import StudentEducationLevel
from app.models.v1.student_filiere import Status
from app.schemas.v1.user import User
from app.schemas.v1.student import Student
from app.schemas.v1.motif import Motif

class StudentDocumentProvidedBase(BaseModel):
     # Number of copies, must be between 0 and 100
    copies_number: Optional[Decimal] = Field(
        None,
        description="Number of copies between 0 and 100, with up to 2 decimal places.",
        gt=0, le=100, decimal_places=2
    )
    
    # Foreign key to student
    student_id: int = Field(..., gt=0)
    
    # Foreign key to document to provide
    document_to_provide_id: int = Field(..., gt=0)


#Input model for creating or updating student-provided documents, inherits from StudentDocumentProvidedBase.
class StudentDocumentProvidedInput(StudentDocumentProvidedBase):
    pass

# Input model for updating the status of a student-provided document.
class StudentDocumentProvidedStatusInput(BaseModel):
    status: Status #The current status of the document (e.g., pending, validated).
    rejection_reason_id: Optional[int] = None  # ID of the motif for rejection reason
    rejection_reason: Optional[str] = None  # Custom rejection reason if no motif is selected


# Input model for filtering student-provided documents.
class FilterStudentDocumentProvidedInput(BaseModel):
    #Filter by document type.
    document_type:Optional[DocumentType]= None
    
    #Filter by student.
    student_id: Optional[int] = None

class StudentDocumentProvided(StudentDocumentProvidedBase):
    #Full model representing a student-provided document, including metadata.

    # Unique identifier for the provided document
    id: int
    
    # Type of document provided by the student
    document_type: DocumentType
    
    #student 
    student:Student
    
    # Filename of the provided document, if applicable
    filename: str | None = None
    
    # Path to the provided file, if applicable
    file_path: Optional[str] = None
    
    # ID of the user who validated the document, if any
    validated_by_id: Optional[int] = None
    
    # Current validation status of the document
    status: Status
    
    # Timestamp for when the document was created
    created_at: datetime
    
    # Timestamp for when the document was last updated
    updated_at: datetime
    
    # User who validated the document
    validated_by: Optional[User] = None
    
    # The expected document to provide
    document_provide: DocumentToProvide
    
    student_education_level:Optional[StudentEducationLevel] = None
    
    # Rejection reason information
    rejection_reason_id: Optional[int] = None
    rejection_reason: Optional[Motif] = None  # Relationship to Motif model
    
    class Config:
        from_attributes = True


class RejectReason(BaseModel):
    custom_reason: bool
    custom_reason_text: Optional[str] = None
    reason_id: Optional[int] = None

class RejectDocument(BaseModel):
    send_notification: bool = False
    reason: RejectReason
    
class RejectEducationLevel(BaseModel):
    reason: RejectReason
    send_notification: Optional[bool] = False


# Schéma pour un groupe de documents associés à un niveau d'éducation
class EducationLevelWithDocuments(BaseModel):
    educationLevel: StudentEducationLevel
    documents: List[StudentDocumentProvided]
    class Config:
        from_attributes = True

# Schéma pour la réponse de la fonction
class StudentDocumentsResponse(BaseModel):
    studentEducationLevelDocumentProvided: List[EducationLevelWithDocuments] = Field(
        default_factory=list,
        description="Liste des niveaux d'éducation avec leurs documents associés, triés avec les documents en attente les plus anciens en premier"
    )
    studentDocumentProvided: List[StudentDocumentProvided] = Field(
        default_factory=list,
        description="Liste des documents sans association à un niveau d'éducation"
    )
    
    class Config:
        from_attributes = True
        


class EducationLevelBase(BaseModel):
    id: int
    name: str
    student_id: int
    education_level_id: int
    domain_id: int
    country_id: int
    city_id: int
    school: Optional[str] = None
    specialization: Optional[str] = None
    is_current: bool
    mention: Mention
    mark: Optional[float] = None
    total_marks: Optional[float] = None
    diploma_status: DiplomaStatus
    graduation_year: Optional[int] = None
    validated_by_id: Optional[int] = None
    status: Status
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class EducationLevelWithDocumentsWithDocuments(StudentEducationLevel):
    """
    Modèle combinant un niveau d'éducation avec ses documents associés
    """
    student:Student
    # Liste des documents associés
    documents: List[StudentDocumentProvided]

    class Config:
        from_attributes = True


# Modèles pour les réponses des fonctions
class OtherDocumentsResponse(BaseModel):
    """
    Réponse pour la fonction get_other_student_documents
    """
    documents: List[StudentDocumentProvided]
    total: int
    
    class Config:
        from_attributes = True


class EducationLevelDocumentsResponse(BaseModel):
    """
    Réponse pour la fonction get_education_level_documents
    """
    education_levels: List[EducationLevelWithDocumentsWithDocuments]
    total: int
    
    class Config:
        from_attributes = True


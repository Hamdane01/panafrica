from pydantic import BaseModel,Field, constr
from typing import Optional
from datetime import datetime
from app.models.v1.legal_document import LegalType, LegalAudience

class LegalDocumentInput(BaseModel):
    """
    Schema for creating a new legal document.

    Attributes:
        type (LegalType): Type of the document ('terms' or 'privacy').
        audience (LegalAudience): Target audience of the document ('school' or 'student').
        content (str): The content of the legal document.
        version (str): Version number of the document. Default is "1.0".
    """
    type: LegalType = Field(..., description="Type of document: terms or privacy")
    audience: LegalAudience = Field(..., description="Audience: student or school")
    content: str = Field(..., min_length=10, description="Content of the legal document")
    version: str = Field(default="1.0", description="Version of the document, default is '1.0'")


    
    
class LegalDocument(BaseModel):
    """
    Schema for returning legal document information in API responses.

    Attributes:
        id (int): Unique identifier of the document.
        type (LegalType): Type of the document ('terms' or 'privacy').
        audience (LegalAudience): Target audience of the document.
        content (str): Content of the legal document.
        version (str): Version number of the document.
        updated_at (datetime): Last updated timestamp.
    """
    id: int
    type: LegalType
    audience: LegalAudience
    content: str
    version: str
    updated_at: datetime

    class Config:
        from_attributes = True

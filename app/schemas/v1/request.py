from pydantic import BaseModel, Field,validator
from datetime import datetime
from app.schemas.v1.student import Student
from app.schemas.v1.user import User
from app.schemas.v1.motif import Motif
from app.models.v1.request import *
from typing import Optional,Dict, Any

class RequestBase(BaseModel):
    entity_type: EntityType  # Type d'entité (école, filière, condition d'accès)
    request_type: RequestType  # Type de demande (ajout, modification, suppression)
    entity_id: Optional[int] = None  # ID de l'entité à modifier ou supprimer (facultatif pour l'ajout)
    data: Optional[Dict[str, Any]] = None  # Données de la demande (pour ajout ou modification)

   

# Pydantic model for the input data of a request
class RequestInput(RequestBase):
    """
    Model for input data when creating or updating a request.
    Inherits from RequestBase for shared attributes.
    """
    pass  # Inherits from RequestBase, no additional fields are needed

class SearchRequestsInput(BaseModel):
    entity_type: Optional[EntityType]=None # Entity type (school, program, admission requirement)
    request_type: Optional[RequestType]=None # Request type (add, modify, delete)
    status: Optional[RequestStatus]=None # Request status (add, modify, delete)
 
class ValidRequestInput(BaseModel):
    status: RequestStatus   
    rejection_reason: Optional[str]=None   
    motif_id: Optional[int]  =None 
    

# Pydantic model for representing a request, with additional fields and relationships
class Request(RequestBase):
    """
    Model for representing a request entity with detailed information.
    This model includes both attributes and related entities such as Student and User.
    """
    id: int  # ID of the request (primary key)
    status: RequestStatus  # The status of the request (Pending, Approved, Rejected)
    rejection_reason: Optional[str]=None 
    motif: Optional[Motif]=None 
    created_at: datetime  # Timestamp of when the request was created
    created_by: Optional[User] = None  # User who created the request (optional, may be null)
    created_by_student: Optional[Student] = None  # Student who created the request (optional, may be null)
    validated_by: Optional[User] = None  # User who validated the request (optional, may be null)
    validated_at: Optional[datetime] = None  # Timestamp when the request was validated (optional)

    class Config:
        """Configuration for Pydantic models to allow ORM compatibility."""
        from_attributes = True  # Tells Pydantic to treat ORM models as dicts (useful for SQLAlchemy models)

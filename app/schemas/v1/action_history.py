from pydantic import BaseModel,Field
from datetime import datetime,date
from typing import List,Optional
from app.schemas.v1.user import User
from app.schemas.v1.student import Student
from app.models.v1.action_history import ActionType,Entity
from enum import Enum

# Enum for sorting fields
class SortBy(str, Enum):
    """Defines fields that can be used for sorting fee records."""
    user = "user"
    student = "student"
    action_type = "action_type"
    entity = "entity"



# Base model for Action History, used for logging actions taken by users on specific entities
class ActionHistoryBase(BaseModel):
    
    # Type of action performed, based on ActionType Enum
    action_type: ActionType
    
    # Entity on which the action was performed, based on Entity Enum
    entity: Entity

    # ID of the entity acted upon, if applicable; optional and must be non-negative
    entity_id: Optional[int] = Field(None, ge=0)
    
    # Additional details or notes about the action; optional
    details: Optional[str] = Field(None)

class ActionHistoryInput(BaseModel):
    pass

class SearchActionsHistoryInput(BaseModel):

    search:Optional[str] = ""
    
    # ID of the user who performed the action; optional and must be non-negative
    user_id: Optional[int] = Field(None, ge=0)
    
    # ID of the student associated with the action, if applicable; optional and must be non-negative
    student_id: Optional[int] = Field(None, ge=0)
    
    # Type of action performed, based on ActionType Enum
    action_type: Optional[ActionType]=None
    
    # Entity on which the action was performed, based on Entity Enum
    entity: Optional[Entity]=None

    # ID of the entity associated with the action, if applicable; optional and must be non-negative
    entity_id: Optional[int] = Field(None, ge=0)
    
    # Optional date field with None as default value
    creation_date: Optional[date] = Field(default="", description="Filter by creation date .")

    sort_by: SortBy = Field(default=SortBy.user, description="Field to sort results by.")
    order: str = Field(default='asc', description="Sort order: 'asc' for ascending or 'desc' for descending.")


# Extended model for Action History with additional fields, including timestamps and relationships
class ActionHistory(ActionHistoryBase):
    # Unique identifier for the action record
    id: int
    
    # ID of the user who performed the action; optional and must be non-negative
    user_id: Optional[int] = Field(None, ge=0)
    
    # ID of the student associated with the action, if applicable; optional and must be non-negative
    student_id: Optional[int] = Field(None, ge=0)
    
    # Timestamp indicating when the action was created
    created_at: datetime
    
    # Timestamp indicating when the action was last updated
    updated_at: datetime
    
    # User who performed the action, with relationship to the User schema; optional
    user: Optional[User] = None
    
    # List of students associated with this action, with relationship to the Student schema
    student: Optional[Student]= None

    class Config:
        # Enable ORM mode to allow compatibility with SQLAlchemy models
        from_attributes = True




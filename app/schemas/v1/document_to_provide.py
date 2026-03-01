from pydantic import BaseModel,Field, validator
from datetime import datetime
from typing import List,Optional

class DocumentToProvideBase(BaseModel):
    # Name of the document, minimum length of 3 characters
    name: str = Field(..., min_length=3)
    
    # Number of copies required for the document
    copies_number: Optional[int] = None
    
    # Flag to indicate whether the document is mandatory
    is_required: bool = False
    
    @validator('copies_number', pre=True)
    def default_copies(cls, v):
        return 1 if v is None else v

class DocumentToProvideInput(DocumentToProvideBase):
    # Inherits from DocumentToProvideBase, used for input data
    pass

class DocumentToProvide(DocumentToProvideBase):
    # Unique identifier for each document
    id: int
    
    short_name:Optional[str]=None
    
    # Timestamp for when the document entry was created
    created_at: datetime
    
    # Timestamp for when the document entry was last updated
    updated_at: datetime

    class Config:
        # Enables ORM mode for SQLAlchemy compatibility
        from_attributes = True
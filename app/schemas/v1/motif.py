from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class MotifBase(BaseModel):
    # The name of the motif with a minimum length of 3 characters
    name: str = Field(..., min_length=3)

class MotifInput(MotifBase):
    # Inherits from MotifBase, used for input data when creating or updating a motif
    pass

class Motif(MotifBase):
    # Unique identifier for each motif
    id: int
        
    # Timestamp for when the motif was created
    created_at: datetime
    
    # Timestamp for when the motif was last updated
    updated_at: datetime

    class Config:
        # Enables ORM mode for compatibility with SQLAlchemy
        from_attributes = True # orm_mode est obsolète -> from_attributes



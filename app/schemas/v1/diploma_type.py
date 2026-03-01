from pydantic import BaseModel, Field
from datetime import datetime


class DiplomaTypeBase(BaseModel):
    # The name of the diploma type with a minimum length of 3 characters
    name: str = Field(..., min_length=3)

class DiplomaTypeInput(DiplomaTypeBase):
    # Inherits from DiplomaTypeBase, used for input data when creating or updating a diploma type
    pass

class DiplomaType(DiplomaTypeBase):
    # Unique identifier for each diploma type
    id: int
    
    # Timestamp for when the diploma type was created
    created_at: datetime
    
    # Timestamp for when the diploma type was last updated
    updated_at: datetime

    class Config:
        # Enables ORM mode for compatibility with SQLAlchemy
        from_attributes = True # orm_mode est obsolète -> from_attributes



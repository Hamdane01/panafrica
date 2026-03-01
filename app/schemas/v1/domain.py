from pydantic import BaseModel,Field
from datetime import datetime

class DomainBase(BaseModel):
    # The name of the domain with a minimum length of 3 characters
    name: str = Field(..., min_length=2)

class DomainInput(DomainBase):
    # Inherits from DomainBase, used for input data when creating or updating a domain
    pass

class Domain(DomainBase):
    # Unique identifier for each domain
    id: int
    
    # Timestamp for when the domain was created
    created_at: datetime
    
    # Timestamp for when the domain was last updated
    updated_at: datetime

    class Config:
        # Enables ORM mode for compatibility with SQLAlchemy
        from_attributes = True



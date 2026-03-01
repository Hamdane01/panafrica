from pydantic import BaseModel,Field
from datetime import datetime
from typing import List

class CurrencyBase(BaseModel):
    # Name of the currency, must be at least 3 characters long
    name: str = Field(..., min_length=3)
    # Name of the currency, must be at least 2 characters long
    code: str = Field(..., min_length=2)

class CurrencyInput(CurrencyBase):
    # Inherits from CurrencyBase, allowing for additional input-specific fields if needed
    pass

class Currency(CurrencyBase):
    # Unique identifier for the currency
    id: int
    
    # Timestamps for tracking when the currency was created and last updated
    created_at: datetime
    updated_at: datetime

    class Config:
        # Enable ORM mode to allow compatibility with SQLAlchemy models
        from_attributes = True

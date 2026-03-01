from pydantic import BaseModel, Field,validator
from datetime import datetime
from typing import Optional
from app.models.v1.fee import *
from app.schemas.v1.session import Session
from app.schemas.v1.student import Student

# Enum for sorting fields
class SortBy(str, Enum):
    """Defines fields that can be used for sorting fee records."""
    name = "name"
    category = "category"
    applicable_to = "applicable_to"

# Base model for fee details
class FeeBase(BaseModel):
    """Base schema representing core attributes of a fee."""
    name: str = Field(..., description="Name of the fee", max_length=50)
    amount: float = Field(..., gt=0, description="Fee amount must be positive.")
    category: Category
    applicable_to: ApplicableTo
    description: Optional[str] = Field(None, max_length=255, description="Optional description of the fee.")

class FeeInput(FeeBase):
    """
    Schema for creating a new fee entry with validation.
    
    Validates:
    - `name` .
    - `amount` must be greater than zero.
    """
    @validator("name")
    def validate_name(cls, value):
        if not value.strip():
            raise ValueError("Fee name cannot be empty or just whitespace")
        if len(value) < 3 or len(value) > 50:
            raise ValueError("Fee name must be between 3 and 50 characters")
        return value

# Model for search and filter options with sorting
class SearchFeesInput(BaseModel):
    """
    Schema for searching and filtering fee entries.
    
    Fields:
    - `search`: Text search across fee fields.
    - `category`: Filter by fee category (optional).
    - `applicable_to`: Filter by entity type the fee applies to (optional).
    - `sort_by`: Field by which to sort results.
    - `order`: Sort order, 'asc' for ascending or 'desc' for descending.
    """
    search: Optional[str] = Field(default='', description="Text-based search query.")
    category: Optional[Category] = Field(default=None, description="Filter by fee category.")
    applicable_to: Optional[ApplicableTo] = Field(default=None, description="Filter by entity type.")
    sort_by: SortBy = Field(default=SortBy.name, description="Field to sort results by.")
    order: str = Field(default='asc', description="Sort order: 'asc' for ascending or 'desc' for descending.")

class Fee(FeeBase):
    """Detailed schema representing a fee with additional metadata."""
    id: int
    session: Session  # Link to associated session
    created_at: datetime  # Record creation timestamp
    updated_at: datetime  # Record update timestamp

    class Config:
        from_attributes = True  # Enables ORM mode for SQLAlchemy compatibility
        
        
class FeePaymentStatus(BaseModel):
    fee: Fee
    student: Optional[Student]=None
    total_paid:int
    fee_status:FeePaymentStatus
  

    class Config:
        from_attributes = True  # Enables ORM mode for SQLAlchemy compatibility
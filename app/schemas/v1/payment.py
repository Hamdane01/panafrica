from pydantic import BaseModel, Field, validator, root_validator
from datetime import datetime,date
from typing import Optional
from app.models.v1.payment import *
from app.models.v1.student import Gender
from app.schemas.v1.fee import *
from app.schemas.v1.student import *

#Enum to define sorting fields for student and school site data.
class SortBy(str, Enum):
    student = "student"
    gender = "gender"
    country = "country"
    nationality = "nationality"
    city = "city"
    school_site = "school_site"
    filiere = "filiere"
    domain = "domain"
    training_level = "training_level"
    fee = "fee"
    category = "category"
    applicable_to = "applicable_to"
    payment_method = "payment_method"
    provider = "provider"
    status = "status"
    date = "date"
    

class PaymentBase(BaseModel):
    
    fee_id: int = Field(..., gt=0, description="Fee ID must be positive")
    amount: float = Field(..., gt=0, description="Payment amount must be positive")
    payment_method: PaymentMethod #Enum defining the payment method, e.g., cash, cheque, bank transfer, online.
    reference_number: Optional[str]= Field(None, description="Reference number, if payment method is transfer or transaction ID if payment method is online") # Unique reference number required for bank transfers  or transaction ID if payment method is online.
    cheque_number: Optional[str] = Field(None, description="Cheque number, if payment method is cheque")
    bank_name: Optional[str] = Field(None, description="Bank name for cheque or transfer payments")
    #card_last4: Optional[str] = Field(None, max_length=4, description="Last 4 digits of card for card payments")
    #

class PaymentInput(PaymentBase):
    """
    Schema for validating input when creating a new payment entry.
    
    Includes additional validation rules based on `payment_method`.
    """
    
    student_id: int = Field(..., gt=0, description="Student ID must be positive")
    currency: str = "usd"

    @validator("amount")
    def validate_amount(cls, v):
        if v <= 0:
            raise ValueError("Amount must be a positive value.")
        # Add any additional checks here, such as a maximum limit
        return v

    @validator("reference_number", pre=True, always=True)
    def check_transfer(cls, v, values):
        """Validates that `reference_number` is present if `payment_method` is `bank_transfer`."""
        if values.get("payment_method") == PaymentMethod.bank_transfer and not v:
            raise ValueError("Reference number is required for transfer payments")
        return v

    @validator("cheque_number", pre=True, always=True)
    def check_cheque(cls, v, values):
        """Validates that `cheque_number` is present if `payment_method` is `cheque`."""
        if values.get("payment_method") == PaymentMethod.cheque and not v:
            raise ValueError("Cheque number is required for cheque payments")
        return v

    # @validator("provider", pre=True, always=True)
    # def check_online_provider(cls, v, values):
    #     """Validates that `provider` is present if `payment_method` is `online`."""
    #     if values.get("payment_method") == PaymentMethod.online and not v:
    #         raise ValueError("Provider is required for online payments")
    #     return v
    
class OnlinePaymentInput(BaseModel):
    #student_session_id: int = Field(..., gt=0, description="Student session ID must be positive")
    fee_id: int = Field(None, gt=0, description="Fee ID must be positive")
    #amount: float = Field(..., gt=0, description="Payment amount must be positive")
    currency: str = "usd"
    success_url: str = Field(..., description="Success url")
    cancel_url: str = Field(..., description="Cancel amount must be positive")

#Input model for searching payments relationships with various filter options.
class SearchPaymentsInput(BaseModel):
    
    search: Optional[str] = Field(default='', description="Text-based search query.")
    student_id: Optional[int] = Field(default=None, description="Filter by student ID.")
    gender: Optional[Gender] = Field(default=None, description="Filter by student gender.")
    country_id: Optional[int] = Field(default=None, description="Filter by country ID.")
    nationality_id: Optional[int] = Field(default=None, description="Filter by nationality ID.")
    city_id: Optional[int] = Field(default=None, description="Filter by city ID.")
    school_site_id: Optional[int] = Field(default=None, description="Filter by school site ID.")
    filiere_id: Optional[int] = Field(default=None, description="Filter by filiere ID.")
    domain_id: Optional[int] = Field(default=None, description="Filter by domain ID.")
    training_level_id: Optional[int] = Field(default=None, description="Filter by training level ID.")
    fee_id: Optional[int] = Field(default=None, description="Filter by fee ID.")
    category: Optional[Category] = Field(default="", description="Filter by category.")
    applicable_to: Optional[ApplicableTo] = Field(default="", description="Filter by applicable to.")
    payment_method: Optional[PaymentMethod] = Field(default="", description="Filter by payment method.")
    provider: Optional[OnlineProvider] = Field(default="", description="Filter by provider .")
    status: Optional[PaymentStatus] = Field(default="", description="Filter by status .")
    start_date: Optional[date] = Field(default="", description="Filter by start date .")
    end_date: Optional[date] = Field(default="", description="Filter by end date .")
    sort_by: SortBy = Field(default=SortBy.student, description="Field to sort results by.")
    order: str = Field(default='asc', description="Sort order: 'asc' for ascending or 'desc' for descending.")

class cancelPaymentInput(BaseModel):
    cancelled_reason:str = Field(..., min_length=3, max_length=255, description="Reason for canceling the payment")

class Payment(PaymentBase):
    """
    Schema for returning payment details in a response.
    
    Fields:
        - `id` (int): Unique identifier of the payment record.
        - `date` (datetime): Date and time the payment was made.
        - `created_at` (datetime): Timestamp of when the record was created.
        - `updated_at` (datetime): Timestamp of the most recent update to the record.
    """
    id: int
    provider: Optional[OnlineProvider] = Field(None, description="Online payment provider, e.g., PayPal, Stripe")
    receipt_number:str
    cancelled_reason:Optional[str]=''
    student_id:Optional[int]=None
    created_by_id:Optional[int]=None
    status:PaymentStatus
    date: datetime
    student:Student
    created_by:Optional[User]=None
    cancelled_by:Optional[User]=None
    fee:Fee
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
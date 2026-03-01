from pydantic import BaseModel, Field, EmailStr
from typing import Optional

class BillingInfoBase(BaseModel):
    """
    Base schema for BillingInfo, contains common fields.
    This is used for both creation and update of billing info.
    """
    company_name: str = Field(..., min_length=3, max_length=255, description="The name of the company")
    address: str = Field(..., min_length=3, max_length=255, description="The billing address")
    first_name: str = Field(..., min_length=3, max_length=50, description="The first name of the person associated with billing")
    last_name: str = Field(..., min_length=3, max_length=50, description="The last name of the person associated with billing")
    phone_number: Optional[str]= Field(
        None,  # Required field
        pattern=r"^\+?[1-9][0-9]{7,14}$",
        description="A valid phone number in E.164 format."
    )
    email: Optional[EmailStr] = Field(None, description="The email address for contact")
    country_id:int = Field(...,  ge=1,description="The ID of the country")
    city_id: int = Field(..., ge=1, description="The ID of the city")

    class Config:
        from_attributes = True  # Allows the schema to work with SQLAlchemy models


class BillingInfoInput(BillingInfoBase):
    """
    Schema for updating an existing BillingInfo.
    This includes all fields except for ID.
    """
    pass


class BillingInfo(BillingInfoBase):
    """
    Schema for outputting BillingInfo to the client.
    This is used when sending data back to the client.
    """
    id: int
    user_id: int

    class Config:
        from_attributes = True  # Allows the schema to work with SQLAlchemy models

from pydantic import BaseModel,Field,EmailStr
from datetime import datetime

class ContactMessageBase(BaseModel):
    name: str = Field(..., title="Name of contact", min_length=3)
    email: EmailStr = Field(..., title="Email of contact")
    # Phone number of the school, must match international format
    phone: str = Field(..., pattern=r"^\+?[1-9][0-9]{7,14}$")
    object: str = Field(..., title="Object of contact", min_length=3, max_length=100)
    message: str = Field(..., title="Message of contact", min_length=3, max_length=500)

class ContactMessageInput(ContactMessageBase):
    pass
    
class ContactMessage(ContactMessageBase):
    id: int  # Unique ID for the contact.
    created_at: datetime  # When the contact was created.
    updated_at: datetime  # When the contact was last updated.

    class Config:
        from_attributes = True # Enable ORM mode for compatibility with SQLAlchemy.
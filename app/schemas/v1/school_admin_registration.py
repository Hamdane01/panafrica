from datetime import datetime
from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, validator


class StatusRequest(str, Enum):
    """
    Enumeration of possible statuses for a school admin registration request.
    """
    new = "New"
    accepted = "Accepted"
    declined = "Declined"


class SchoolAdminRegistrationRequestBase(BaseModel):
    """
    Base schema for school admin registration requests.
    Contains common fields for all operations (creation, reading, updating).
    """
    first_name: str = Field(
        ..., 
        min_length=2,
        max_length=50, 
        description="Administrator's first name",
        example="Muhammad"
    )
    last_name: str = Field(
        ..., 
        min_length=2,
        max_length=50, 
        description="Administrator's last name",
        example="Khwarizmi"
    )
    email: EmailStr = Field(
        ..., 
        description="Unique email address of the administrator",
        example="muhammad.khwarizmi@example.com"
    )
    phone: Optional[str] = Field(
        None, 
        max_length=20, 
        description="Phone number (optional)",
        example="+212612345678"
    )
    country_id: int = Field(
        ..., 
        gt=0,
        description="ID of the country where the school is located",
        example=1
    )
    school_id: int = Field(
        ..., 
        gt=0,
        description="ID of the school concerned",
        example=42
    )
    
    @validator('phone')
    def validate_phone(cls, v):
        if v is not None and v != "":  # Vérifier que v n'est pas None et n'est pas vide
            v = v.replace(" ", "")
            if len(v) > 0:  # Vérifier que la chaîne n'est pas vide après le remplacement des espaces
                if not (v.startswith('+') or v[0].isdigit()):
                    raise ValueError('Phone number must start with "+" or a digit')
                if not all(c.isdigit() for c in v[1:]):
                    raise ValueError('Phone number must contain only digits after the first character')
        return v


class SchoolAdminRegistrationRequestCreate(SchoolAdminRegistrationRequestBase):
    """
    Schema used for creating a new registration request.
    Inherits the base fields and adds creation-specific fields.
    """
    pass


class SchoolAdminRegistrationRequestUpdate(BaseModel):
    """
    Schema used for updating an existing registration request.
    All fields are optional to allow partial updates.
    """
    first_name: Optional[str] = Field(
        None, 
        min_length=2,
        max_length=50, 
        description="Administrator's first name"
    )
    last_name: Optional[str] = Field(
        None, 
        min_length=2,
        max_length=50, 
        description="Administrator's last name"
    )
    email: Optional[EmailStr] = Field(
        None, 
        description="Unique email address of the administrator"
    )
    phone: Optional[str] = Field(
        None, 
        max_length=20, 
        description="Phone number (optional)"
    )
    country_id: Optional[int] = Field(
        None, 
        gt=0,
        description="ID of the country where the school is located"
    )
    school_id: Optional[int] = Field(
        None, 
        gt=0,
        description="ID of the school concerned"
    )
    status: Optional[StatusRequest] = Field(
        None, 
        description="Current status of the request"
    )
    
    @validator('phone')
    def validate_phone(cls, v):
        if v is not None and v != "":  # Vérifier que v n'est pas None et n'est pas vide
            v = v.replace(" ", "")
            if len(v) > 0:  # Vérifier que la chaîne n'est pas vide après le remplacement des espaces
                if not (v.startswith('+') or v[0].isdigit()):
                    raise ValueError('Phone number must start with "+" or a digit')
                if not all(c.isdigit() for c in v[1:]):
                    raise ValueError('Phone number must contain only digits after the first character')
        return v


class UserOut(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: str

    class Config:
        from_attributes = True


class SchoolOut(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class CountryOut(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


# Modifier le modèle SchoolAdminRegistrationRequestOut pour rendre le champ user optionnel
class SchoolAdminRegistrationRequestOut(SchoolAdminRegistrationRequestBase):
    """
    Complete schema for reading a registration request, including all fields.
    Used for API responses when retrieving information.
    """
    id: int = Field(
        ..., 
        description="Unique identifier of the request"
    )
    ip_request: Optional[str] = Field(
        None, 
        description="IP address from which the request was submitted"
    )
    request_date: datetime = Field(
        ..., 
        description="Submission date of the request"
    )
    status: StatusRequest = Field(
        ..., 
        description="Current status of the request"
    )
    created_at: datetime = Field(
        ..., 
        description="Record creation date"
    )
    updated_at: datetime = Field(
        ..., 
        description="Record last update date"
    )
    # Rendre user optionnel puisque c'est une relation 0 ou 1
    user: Optional[UserOut] = Field(
        None, 
        description="User associated with this request (can be null)"
    )
    school: SchoolOut = Field(
        ..., 
        description="School associated with this request"
    )
    country: CountryOut = Field(
        ..., 
        description="Country associated with this request"
    )

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "first_name": "Muhammad",
                "last_name": "Khwarizmi",
                "email": "muhammad.khwarizmi@example.com",
                "phone": "+212612345678",
                "country_id": 1,
                "school_id": 42,
                "request_date": "2023-05-15T14:30:00",
                "status": "pending",
                "ip_request": "192.168.1.1",
                "created_at": "2023-05-15T14:30:00",
                "updated_at": "2023-05-15T14:30:00",
                "user": {
                    "id": 1,
                    "first_name": "John",
                    "last_name": "Doe",
                    "email": "john.doe@example.com"
                },
                "school": {
                    "id": 42,
                    "name": "Sample School",
                    "address": "123 School St."
                },
                "country": {
                    "id": 1,
                    "name": "Morocco"
                }
            }
        }


class SchoolAdminRegistrationRequestList(BaseModel):
    """
    Schema for list responses with pagination.
    """
    items: list[SchoolAdminRegistrationRequestOut]
    total: int = Field(..., description="Total number of items")
    page: int = Field(..., description="Current page")
    size: int = Field(..., description="Number of items per page")
    pages: int = Field(..., description="Total number of pages")

    class Config:
        json_schema_extra = {
            "example": {
                "items": [
                    {
                        "id": 1,
                        "first_name": "Muhammad",
                        "last_name": "Khwarizmi",
                        "email": "muhammad.khwarizmi@example.com",
                        "phone": "+33123456789",
                        "country_id": 1,
                        "school_id": 42,
                        "request_date": "2023-05-15T14:30:00",
                        "status": "accepted",
                        "ip_request": "192.168.1.1",
                        "created_at": "2023-05-15T14:30:00",
                        "updated_at": "2023-05-15T14:30:00",
                        "user": {
                            "id": 1,
                            "first_name": "John",
                            "last_name": "Doe",
                            "email": "john.doe@example.com"
                        },
                        "school": {
                            "id": 42,
                            "name": "Sample School",
                            "city_id": 1,
                            "address": "123 School St."
                        },
                        "country": {
                            "id": 1,
                            "name": "Morocco"
                        }
                    }
                ],
                "total": 42,
                "page": 1,
                "size": 10,
                "pages": 5
            }
        }
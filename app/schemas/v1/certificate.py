from pydantic import BaseModel, Field,validator
from typing import Optional, List
from datetime import date,datetime

class CertificateBase(BaseModel):
    title: str = Field(
        ..., 
        min_length=5, 
        max_length=100, 
        description="Title of the certificate, e.g., 'Certificate of registration'."
    )
    body: str = Field(
        ..., 
        min_length=10, 
        description="Main content or body of the certificate. Should be detailed."
    )    
    footer: str =  Field(
        ..., 
        min_length=10,
        max_length=200, description="Footer text for the certificate, if any")
    

    class Config:
        from_attributes = True


class CertificateInput(CertificateBase):
    """
    Schema for creating or update certificate content settings.
    """
    pass


class Certificate(CertificateBase):
    id: int = Field(..., description="Unique ID of the certificate content settings")
    issue_date: date = Field(..., description="Date when the certificate is issued")

    class Config:
        from_attributes = True

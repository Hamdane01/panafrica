# app/schemas/v1/contact.py

from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class ContactMessageInput(BaseModel):
    """Schéma d'entrée pour un message de contact"""
    full_name: str = Field(..., min_length=2, max_length=100, description="Nom complet de l'expéditeur")
    email: EmailStr = Field(..., description="Email de contact")
    subject: str = Field(..., min_length=5, max_length=200, description="Sujet du message")
    message: str = Field(..., min_length=10, max_length=2000, description="Contenu du message")
    recaptcha_token: str = Field(..., description="Token reCAPTCHA pour la vérification")
    
    class Config:
        json_schema_extra = {
            "example": {
                "full_name": "Jean Dupont",
                "email": "jean.dupont@email.com",
                "subject": "Demande d'information sur les formations",
                "message": "Bonjour, je souhaiterais avoir plus d'informations sur vos formations en informatique...",
                "recaptcha_token": "03AGdBq25..."
            }
        }

class ContactMessageCreate(BaseModel):
    """Schéma pour la création en base (sans recaptcha_token)"""
    full_name: str
    email: EmailStr
    subject: str
    message: str
    client_ip: Optional[str] = None
    user_agent: Optional[str] = None
    recaptcha_score: Optional[float] = None

class ContactMessageOutput(BaseModel):
    """Schéma de sortie pour un message de contact"""
    id: int
    full_name: str
    email: str
    subject: str
    message: str
    client_ip: Optional[str]
    recaptcha_score: Optional[float]
    created_at: datetime
    
    class Config:
        from_attributes = True

class ContactMessageResponse(BaseModel):
    """Réponse après soumission d'un message de contact"""
    success: bool
    message: str
    recaptcha_score: Optional[float] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Votre message a été envoyé avec succès. Nous vous répondrons dans les plus brefs délais.",
                "recaptcha_score": 0.9
            }
        }
from datetime import datetime
from pydantic import BaseModel, Field
from typing import List, Optional
from app.models.v1.template_letter import TemplateLetterType
from app.schemas.v1.tag_template_letter import TagTemplateLetterOutput

class LightDefaultTemplateLetter(BaseModel):
    id: int = Field(..., example=1)
    ref: str = Field(..., example="confirmation_registration_student")
    name: str = Field(..., example="Confirmation d'inscription")
    tag_template_letters: List[TagTemplateLetterOutput]

class TemplateLetterBase(BaseModel):
    name: str = Field(..., example="Bienvenue")
    subject: str = Field(..., example="Votre inscription")
    content: str = Field(..., example="Bonjour {{ first_name }},\n\nBienvenue à notre plateforme !")
    is_active: bool = Field(default=True)
    template_letter_type: TemplateLetterType = Field(..., example="EMAIL")

class TemplateLetterInput(TemplateLetterBase):
    default_template_letter_id: int = Field(..., example=1)

class TemplateLetterOutput(TemplateLetterBase):
    id: int = Field(..., example=1)
    default_template_letter: LightDefaultTemplateLetter
    default_template_letter_id: Optional[int] = None
    created_at: datetime = Field(..., example=datetime.now())
    updated_at: datetime = Field(..., example=datetime.now())
    
    class Config:
        from_attributes = True

class TemplateLetterListResponse(BaseModel):
    templates: List[TemplateLetterOutput]
    totalCount: int

    class Config:
        from_attributes = True

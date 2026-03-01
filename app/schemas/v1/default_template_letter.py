from pydantic import BaseModel, Field
from typing import List, Optional
from app.models.v1.default_template_letter import TemplateEnum
from app.models.v1.template_letter import TemplateLetterType
from app.schemas.v1.tag_template_letter import TagTemplateLetterOutput

class LightTemplateLetter(BaseModel):
    id: int = Field(..., example=1)
    name: str = Field(..., example="Bienvenue")
    subject: str = Field(..., example="Votre inscription")
    content: str = Field(..., example="Bonjour {{ first_name }},\n\nBienvenue à notre plateforme !")
    is_active: bool = Field(default=True)
    template_letter_type: TemplateLetterType = Field(..., example="EMAIL")

class LightTemplateLetter2(BaseModel):
    id: int = Field(..., example=1)
    name: str = Field(..., example="Bienvenue")
    is_active: bool = Field(default=True)
    template_letter_type: TemplateLetterType = Field(..., example="EMAIL")
    
class DefaultTemplateLetterBase(BaseModel):
    ref: TemplateEnum = Field(..., example="confirmation_registration_student")
    template_letter_id: Optional[int] = None
    template_letter_type: TemplateLetterType = Field(..., example="EMAIL")
    name: str = Field(..., example="Confirmation d'inscription")
    description: str = Field(..., example="Description du template")

class DefaultTemplateLetterInput(DefaultTemplateLetterBase):
    pass

class DefaultTemplateLetterOutput(DefaultTemplateLetterBase):
    id: int = Field(..., example=1)
    template_letter: Optional[LightTemplateLetter] = None
    tag_template_letters: List[TagTemplateLetterOutput]
    template_letters: List[LightTemplateLetter]

    class Config:
        from_attributes = True

class DefaultTemplateLetterMinOutput(DefaultTemplateLetterBase):
    id: int = Field(..., example=1)
    tag_template_letters: List[TagTemplateLetterOutput]
    template_letters: List[LightTemplateLetter2]

    class Config:
        from_attributes = True

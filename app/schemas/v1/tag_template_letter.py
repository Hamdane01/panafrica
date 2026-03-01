from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class TagTemplateLetterBase(BaseModel):
    tag: str = Field(..., example="{{ first_name }}", description="Code de remplacement dans le contenu du template")
    name: str = Field(..., example="Nom", description="Nom lisible du tag")
    description: Optional[str] = Field(None, example="Description du tag", description="Description du tag")

class TagTemplateLetterInput(TagTemplateLetterBase):
    """
    Schéma d'entrée pour créer ou mettre à jour un tag de template.
    """
    default_template_letter_id: int = Field(..., example=1, description="ID du DefaultTemplateLetter associé")

class TagTemplateLetterOutput(TagTemplateLetterBase):
    """
    Schéma de sortie d'un tag de template avec métadonnées.
    """
    id: int = Field(..., example=1)
    default_template_letter_id: Optional[int] = Field(None, description="ID du DefaultTemplateLetter lié")
    created_at: datetime = Field(..., description="Date de création")
    updated_at: datetime = Field(..., description="Date de mise à jour")

    class Config:
        from_attributes = True

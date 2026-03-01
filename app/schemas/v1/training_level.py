from pydantic import BaseModel,Field
from datetime import datetime
from typing import List, Optional
from app.schemas.v1.education_level import EducationLevel

# Base model for defining a training level, which includes the name, order, and minimum education level.
class TrainingLevelBase(BaseModel):
    name: str = Field(..., min_length=3, description="The name of the training level, must be at least 3 characters long.")
    order: int = Field(..., gt=0, description="The order in which the training level is ranked, must be greater than 0.")
    min_education_level_id: int = Field(..., gt=0, description="The ID of the minimum required education level.")

class TrainingLevelInput(TrainingLevelBase):
    #Input model for creating or updating a training level.

    #Inherits all attributes from `TrainingLevelBase`.
    pass

class TrainingLevel(BaseModel):
    id: int
    name: str = Field(..., min_length=2, description="The name of the training level, must be at least 3 characters long.")
    order: Optional[int] = Field(None, description="The order in which the training level is ranked, must be greater than 0.")
    min_education_level_id: Optional[int] = Field(None, description="The ID of the minimum required education level.")
    created_at: datetime = Field(..., description="The timestamp when the training level was created.")
    updated_at: datetime = Field(..., description="The timestamp when the training level was last updated.")
    min_education_level: Optional[EducationLevel] = Field(None, description="The minimum education level entity associated with this training level.")
    
    class Config:
        from_attributes = True


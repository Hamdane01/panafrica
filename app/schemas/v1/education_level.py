from pydantic import BaseModel,Field
from datetime import datetime
from typing import List
from app.models.v1.education_level import Level

class EducationLevelBase(BaseModel):
    name: str = Field(..., min_length=3)
    order:int = Field(..., gt=0)
    level: Level

class EducationLevelInput(EducationLevelBase):
    pass

class EducationLevel(EducationLevelBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True



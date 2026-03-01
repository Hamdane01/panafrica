from pydantic import BaseModel,Field,validator
from typing import List

class SchoolSiteTrainingLevelBase(BaseModel):
    school_site_id: int 

class SchoolSiteTrainingLevelInput(SchoolSiteTrainingLevelBase):
    training_level_ids: List[int]
    @validator('training_level_ids')
    def check_training_level_ids(cls, v):
        if not v:
            raise ValueError('training_level_ids must not be empty')
        if any(i <= 0 for i in v):
            raise ValueError('All training_level_ids must be positive integers')
        return v

class SchoolSiteTrainingLevel(SchoolSiteTrainingLevelBase):

    class Config:
        from_attributes = True


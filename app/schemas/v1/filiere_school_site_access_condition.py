from pydantic import BaseModel, Field,validator
from app.schemas.v1.filiere_school_site_session import FiliereSchoolSiteSession
from app.schemas.v1.access_condition import AccessCondition
from typing import List

class FiliereSchoolSiteAccessConditionBase(BaseModel):
    # The ID of the Filiere School Site Session, must be a positive integer
    filiere_school_site_session_id: int = Field(..., gt=0)

class FiliereSchoolSiteAccessConditionInput(FiliereSchoolSiteAccessConditionBase):
    # A list of access condition IDs, which must be positive integers
    access_condition_ids: List[int]

    @validator('access_condition_ids')
    def check_access_condition_ids(cls, v):
        # Ensure the list of access condition IDs is not empty
        if not v:
            raise ValueError("Access condition cannot be empty")
        # Ensure all access condition IDs are greater than zero
        if any(access_condition_id <= 0 for access_condition_id in v):
            raise ValueError("All Access condition IDs must be greater than zero")
        return v



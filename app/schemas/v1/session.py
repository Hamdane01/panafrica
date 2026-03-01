from pydantic import BaseModel,Field,validator
from datetime import datetime
from typing import List
import re

#Base model for a session, containing a name with specific format requirements.
class SessionBase(BaseModel):
    # Session name in 'YYYY-YYYY' format
    name: str = Field(..., length=9)

    @validator('name')
    def validate_name(cls, v):
        # Ensure the format is 'YYYY-YYYY' and the end year is one year after the start year
        match = re.fullmatch(r'(\d{4})-(\d{4})', v)
        if match:
            start_year, end_year = map(int, match.groups())
            if end_year != start_year + 1:
                raise ValueError('End year must be exactly one year after start year.')
            return v
        raise ValueError('Invalid format. Expected YYYY-YYYY.')

class SessionInput(SessionBase):
    #Input model for session creation, inherits from SessionBase.
    pass

# Full session base with additional metadata.
class Session(SessionBase):
   
    # Unique identifier for the session
    id: int
    
    # Timestamp for when the session was created
    created_at: datetime
    
    # Timestamp for when the session was last updated
    updated_at: datetime

    class Config:
        from_attributes = True

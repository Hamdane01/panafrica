#app/schemas/v1/user_role.py
from pydantic import BaseModel

#  Base model for user roles.
class UserRoleBase(BaseModel):
    user_id: int #Unique identifier of the user.
    role_id= int

class UserRoleInput(UserRoleBase):
    pass

class UserRole(UserRoleBase):
    id: int

    class Config:
        from_attributes = True


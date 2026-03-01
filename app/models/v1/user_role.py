from sqlalchemy import Table, Column, Integer, ForeignKey
from app.utils.database import Base

user_roles = Table(
    'user_roles',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True, doc="Identifier for the user."),
    Column('role_id', Integer, ForeignKey('roles.id'), primary_key=True, doc="Identifier for the role.")
)

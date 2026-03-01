from sqlalchemy import Table, Column, Integer, ForeignKey
from app.utils.database import Base

school_site_training_level = Table(
    'school_site_training_level',
    Base.metadata,
    Column('training_level_id', Integer, ForeignKey('training_level.id'), primary_key=True),
    Column('school_site_id', Integer, ForeignKey('school_sites.id'), primary_key=True)
)
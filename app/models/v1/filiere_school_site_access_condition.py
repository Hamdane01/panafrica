from sqlalchemy import Table, Column, Integer, ForeignKey
from app.utils.database import Base

# Association table to link FiliereSchoolSiteSession and AccessCondition
filiere_school_site_access_conditions = Table(
    'filiere_school_site_access_conditions',# Name of the association table
    Base.metadata,
    Column(
        'filiere_school_site_session_id',  # Foreign key to the FiliereSchoolSiteSession model
        Integer,  # Data type
        ForeignKey('filiere_school_site_sessions.id'),  # Reference to the primary key of FiliereSchoolSiteSession
        primary_key=True  # This column is part of the primary key
    ),
    Column(
        'access_condition_id',  # Foreign key to the AccessCondition model
        Integer,  # Data type
        ForeignKey('access_conditions.id'),  # Reference to the primary key of AccessCondition
        primary_key=True  # This column is part of the primary key
    )
)

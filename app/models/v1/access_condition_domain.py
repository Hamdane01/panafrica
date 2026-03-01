from sqlalchemy import Table, Column, Integer, ForeignKey
from app.utils.database import Base

# Define the association table 'access_condition_domains' to represent a many-to-many relationship
# between the 'access_conditions' and 'domains' tables.
access_condition_domains = Table(
    'access_condition_domains',# Name of the association table
    Base.metadata,
    Column('access_condition_id', Integer, ForeignKey('access_conditions.id'), primary_key=True), # Column 'access_condition_id' is a foreign key referencing the 'id' column in the 'access_conditions' table.
    Column('domain_id', Integer, ForeignKey('domains.id'), primary_key=True) # Column 'domain_id' is a foreign key referencing the 'id' column in the 'domains' table.
)
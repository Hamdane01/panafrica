from sqlalchemy import Table, Column, Integer, ForeignKey
from app.utils.database import Base

country_currency_association = Table(
    "country_currency_association",
    Base.metadata,
    Column("country_id", Integer, ForeignKey("countries.id"), primary_key=True),
    Column("currency_id", Integer, ForeignKey("currencies.id"), primary_key=True),
)
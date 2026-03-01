from sqlalchemy import Column, Integer, String, Boolean, DateTime
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.v1.country_currency_association import country_currency_association

class Currency(Base):
    __tablename__ = "currencies"

    id = Column(Integer, primary_key=True, index=True)
    
    name = Column(String, unique=True, index=True)  # Currency name (e.g., USD)
    code = Column(String, unique=True)  # Currency code (e.g., USD)
    symbol= Column(String, unique=True)  # Currency symbol (e.g., $)

    # Timestamp for when the Currency record was created
    created_at = Column(DateTime, default=func.now())  # Defaults to the current time when the record is created

    # Timestamp for when the Currency record was last updated
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())  # Updates automatically on record modification

    # Define a relationship to Country through the association table
    countries = relationship(
        "Country",
        secondary=country_currency_association,
        back_populates="currencies",
    )
    users = relationship("User", back_populates="currency")

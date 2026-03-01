from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.utils.database import Base

class BillingInfo(Base):
    __tablename__ = "billing_info"

    # Primary key for this table
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key to the 'users' table, representing the user associated with this billing info
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # The name of the company for billing purposes
    company_name = Column(String, nullable=False)
    
    # Foreign key to the 'countries' table for the country related to this billing info
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=True)
    
    # Foreign key to the 'cities' table for the city related to this billing info
    city_id = Column(Integer, ForeignKey("cities.id"), nullable=True)
    
    # The full address associated with the billing information
    address = Column(String, nullable=False)
    
    # Optional phone number for contact purposes
    phone_number = Column(String, nullable=True)
    
    # Optional email address for contact purposes
    email = Column(String, nullable=True)
    
    # The first name of the person associated with the billing info
    first_name = Column(String, nullable=False)
    
    # The last name of the person associated with the billing info
    last_name = Column(String, nullable=False)

    # Relationship to the 'User' model, where 'user.billing_info' gives access to this model
    user = relationship("User", back_populates="billing_info")
    
    # Relationship to the 'Country' model, where 'country.billing_info' gives access to this model
    country = relationship("Country", back_populates="billing_info")
    
    # Relationship to the 'City' model, where 'city.billing_info' gives access to this model
    city = relationship("City", back_populates="billing_info")
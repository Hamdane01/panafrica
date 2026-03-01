from sqlalchemy import Column, Integer, String, Boolean, DateTime
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.v1.country_currency_association import country_currency_association

class Country(Base):
    # The name of the table in the database
    __tablename__ = "countries"

    # Primary key ID for the country
    id = Column(Integer, primary_key=True, index=True)  # Unique identifier for each country

    # Name of the country (non-nullable and with a maximum length of 255 characters)
    name = Column(String(255), nullable=False)  # Name must be provided
    
    # Code phone of the country (non-nullable and with a maximum length of 10 characters)
    country_phone_code = Column(String(5), nullable=False)  # Phone code must be provided
    
    # ISO code of the country (non-nullable and with a maximum length of 2 characters)
    country_iso = Column(String(2), nullable=False)  # ISO code must be provided

    # Timestamp for when the country record was created
    created_at = Column(DateTime, default=func.now())  # Defaults to the current time when the record is created

    # Timestamp for when the country record was last updated
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())  # Updates automatically on record modification

    # Relationship to the 'SchoolSite' model (a country can have multiple school sites)
    school_sites = relationship('SchoolSite', back_populates='country')  # Connects to the School Site model
    
    # Relationship to the 'School' model (a country can have multiple school sites)
    schools = relationship('School', back_populates='country')  # Connects to the School Site model

    # Relationship to the 'Nationality' model (a country can have multiple nationalities)
    nationalities = relationship("Nationality", back_populates="country")  # Connects to the Nationality model

    # Relationship to the 'City' model (a country can have multiple cities)
    cities = relationship('City', back_populates='country')  # Connects to the City model
    
    # Relationship to the 'Student' model (a country can have multiple students)
    students = relationship('Student', back_populates='country')  # Connects to the Student model

    # Relationship to the 'StudentEducationLevel' model (a country can have students with multiple education levels)
    student_education_levels = relationship('StudentEducationLevel', back_populates='country')  # Connects to the StudentEducationLevel model

    # Relationship with User and Currency
    users = relationship("User", back_populates="country")
    # Define a relationship to Currency through the association table
    currencies = relationship(
        "Currency",
        secondary=country_currency_association,
        back_populates="countries",
    )

    # Relationship with country and BillingInfo
    billing_info = relationship("BillingInfo", back_populates="country")

    admin_requests = relationship("SchoolAdminRegistrationRequest", back_populates="country")
    
    def to_dict(self, include_relationships=False):
        """
        Convert the Country object to a dictionary.
        
        Args:
            include_relationships (bool): If True, include related objects
        
        Returns:
            dict: Dictionary representation of the Country object
        """
        # Base dictionary with core attributes
        result = {
            "id": self.id,
            "name": self.name,
            "country_phone_code": self.country_phone_code,
            "country_iso": self.country_iso,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
        
        # Include relationships if requested
        if include_relationships:
            # Add specific relationships that are safe to serialize
            if hasattr(self, 'currencies') and self.currencies:
                result['currencies'] = [
                    {"id": c.id, "code": c.code, "name": c.name} 
                    for c in self.currencies
                ]
                
            # Add count of related objects instead of full objects to avoid circular references
            if hasattr(self, 'cities') and self.cities:
                result['cities_count'] = len(self.cities)
                
            if hasattr(self, 'schools') and self.schools:
                result['schools_count'] = len(self.schools)
        
        return result
    
    def __iter__(self):
        """
        Make the object iterable to support dict(country) conversion.
        Yields key-value pairs of the country object.
        """
        for key in ['id', 'name', 'country_phone_code', 'country_iso']:
            if hasattr(self, key):
                yield key, getattr(self, key)
        
        # Handle datetime objects separately
        for key in ['created_at', 'updated_at']:
            value = getattr(self, key, None)
            if value:
                yield key, value.isoformat()
            else:
                yield key, None
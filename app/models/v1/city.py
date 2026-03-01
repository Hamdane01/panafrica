from sqlalchemy import Column, Integer, String, Boolean, DateTime,ForeignKey
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

class City(Base):
    __tablename__ = "cities"
    
    # Primary key ID for the city
    id = Column(Integer, primary_key=True, index=True)

    # Name of the city (non-nullable and with a maximum length of 255 characters)
    name = Column(String(255), nullable=False)

    # Indicates whether the city is active or not (default is True)
    is_active = Column(Boolean, default=True)

    # Timestamp for when the city record was created
    created_at = Column(DateTime, default=func.now())

    # Timestamp for when the city record was last updated
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # Foreign key linking to the 'Country' model (city belongs to a country)
    country_id = Column(Integer, ForeignKey("countries.id"))

    # Relationship to the 'Country' model (a country can have multiple cities)
    country = relationship("Country", back_populates="cities")

    # Relationship to the 'SchoolSite' model (a city can have multiple school sites)
    school_sites = relationship('SchoolSite', back_populates='city')

    # Relationship to the 'Student' model (a city can have multiple students)
    students = relationship('Student', back_populates='city')

    # Relationship to the 'StudentEducationLevel' model (a city can have multiple student's education levels)
    student_education_levels = relationship('StudentEducationLevel', back_populates='city')


    # Relationship with city and BillingInfo
    billing_info = relationship("BillingInfo", back_populates="city")
    
    # Relationship with city and School
    schools = relationship("School", back_populates="city")

    def to_dict(self, include_relationships=True):
        """
        Convert the City object to a dictionary.
        
        Args:
            include_relationships (bool): If True, include related objects. Default is True
                                         to ensure country data is always included for Pydantic
        
        Returns:
            dict: Dictionary representation of the City object
        """
        # Base dictionary with core attributes
        result = {
            "id": self.id,
            "name": self.name,
            "is_active": self.is_active,
            "country_id": self.country_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
        
        # Toujours inclure l'objet pays (requis par Pydantic)
        if hasattr(self, 'country') and self.country:
            result['country'] = {
                "id": self.country.id,
                "name": self.country.name,
                "country_iso": self.country.country_iso,
                "country_phone_code": self.country.country_phone_code
            }
        else:
            # Objet pays vide mais présent pour éviter l'erreur Pydantic
            result['country'] = {
                "id": self.country_id,
                "name": "",
                "country_iso": "",
                "country_phone_code": ""
            }
        
        # Inclure d'autres relations si demandé
        if include_relationships:
            # Add count of related objects
            if hasattr(self, 'schools') and self.schools:
                result['schools_count'] = len(self.schools)
                
            if hasattr(self, 'school_sites') and self.school_sites:
                result['school_sites_count'] = len(self.school_sites)
                
            if hasattr(self, 'students') and self.students:
                result['students_count'] = len(self.students)
        
        return result
    
    def __iter__(self):
        """
        Make the object iterable to support dict(city) conversion.
        Yields key-value pairs of the city object.
        """
        for key in ['id', 'name', 'is_active', 'country_id']:
            if hasattr(self, key):
                yield key, getattr(self, key)
        
        # Handle datetime objects separately
        for key in ['created_at', 'updated_at']:
            value = getattr(self, key, None)
            if value:
                yield key, value.isoformat()
            else:
                yield key, None
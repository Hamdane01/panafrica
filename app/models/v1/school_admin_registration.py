from enum import Enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from app.utils.database import Base


class StatusRequest(str, Enum):
    """
    Enumeration of possible statuses for a school administrator registration request.
    
    Attributes:
        new: Newly created request, not yet processed
        accepted: Request approved
        decline: Request declined
    """
    new = "New"
    accepted = "Accepted"
    declined = "Declined"


class SchoolAdminRegistrationRequest(Base):
    """
    Model representing a registration request for a school administrator.
    
    This class stores all the necessary information to process a request for registering 
    a new administrator for a specific school, including personal details and the request's status.
    """
    __tablename__ = 'school_admin_registration_requests'
    
    # Unique identifier for the request
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Administrator's personal information
    first_name = Column(String(50), nullable=False, doc="Administrator's first name")
    last_name = Column(String(50), nullable=False, doc="Administrator's last name")
    email = Column(String(100), nullable=False, doc="Unique email address of the administrator")
    phone = Column(String(20), nullable=True, doc="Phone number (optional)")
    
    # Reference to the country
    country_id = Column(Integer, ForeignKey('countries.id'), nullable=False, doc="Identifier of the country where the school is located")
    # Relationship with the Country table (to be implemented)
    country = relationship("Country", back_populates="admin_requests", doc="Relationship with the country")
    
    # Reference to the school
    school_id = Column(Integer, ForeignKey('schools.id'), nullable=False, doc="Reference to the identifier of the concerned school")
    # Relationship with the School table (to be implemented)
    school = relationship("School", back_populates="admin_requests")
    
    user_id = Column(Integer, ForeignKey('users.id'), nullable=True,default=None, doc="Reference to the identifier of the user")
    # Relationship with the User table (to be implemented)
    user = relationship("User", back_populates="admin_request")

    # Request information
    request_date = Column(DateTime, default=datetime.utcnow, nullable=False, doc="Submission date of the request")
    status = Column(SQLEnum(StatusRequest), nullable=False, default=StatusRequest.new, doc="Current status of the request")
    ip_request = Column(String(45), nullable=True, doc="IP address from which the request was submitted")
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, doc="Record creation date in the database")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False, doc="Last modification date of the record")
    
    def __repr__(self):
        """
        Returns a textual representation of the object for debugging.
        
        Returns:
            str: Formatted string with the ID, email, and status.
        """
        return f"<SchoolAdminRegistrationRequest(id={self.id}, email={self.email}, status={self.status.value})>"

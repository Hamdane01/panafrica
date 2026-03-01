from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Date, Enum as SqlEnum
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.v1.student_session import *
from app.models.v1.student_filiere import *
from app.models.v1.student_education_level import *
from app.models.v1.student_document_provided import *
from app.models.v1.nationality import *
from app.models.v1.action_history import ActionHistory  # Add this import
from datetime import date

from enum import Enum

class Gender(str, Enum):
    male = "Male"
    female = "Female"

class Student(Base):
    __tablename__ = "students"

    # Unique identifier for each student
    id = Column(Integer, primary_key=True, index=True)

    # First name of the student
    first_name = Column(String(255), nullable=False)

    # Last name of the student
    last_name = Column(String(255), nullable=False)    
    
    # Email address of the student, must be unique
    email = Column(String(191), unique=True)

    # Phone number of the student, must be unique
    phone = Column(String(191), nullable=True)

    # Hashed password for student authentication
    password = Column(String(255), nullable=False)

    # Gender of the student, constrained to male or female
    gender = Column(SqlEnum(Gender), nullable=False)

    # Date of birth of the student
    date_of_birth = Column(Date, nullable=True)

    # Place of birth of the student
    birth_place = Column(String(255), nullable=True)

    # Identity number for the student
    identity_number = Column(String(50), nullable=True)

    # Expiry date for the student's identity 
    expiry_date = Column(Date, nullable=True)

    # Address of the student
    address = Column(String(255), nullable=True)

    # Postal code for the student's address
    postal_code = Column(String(255), nullable=True)

    # Path to the student's curriculum vitae
    curriculum_vitae = Column(String(255), nullable=True)

    # Path to the student's image
    image = Column(String(255), nullable=True)

    # Verify Tocken for the student
    verify_code = Column(String(255), nullable=True)

    email_verified = Column(Boolean, default=False)
    phone_verified = Column(Boolean, default=False)
    
    phone_verification_code = Column(String(255), nullable=True)
    phone_verification_expires = Column(DateTime, nullable=True)

    nbr_attempt_phone_verification = Column(Integer, default=0)
    nbr_send_phone_verification = Column(Integer, default=0)
    nbr_send_email_verification = Column(Integer, default=0)
    nbr_attempt_failed_login = Column(Integer, default=0)
    nbr_attempt_reset_password = Column(Integer, default=0)
    
    
    # Status indicating if the student is active
    is_active = Column(Boolean, default=False)
    
    # ID of the user who created this student record
    created_by_id = Column(Integer, ForeignKey("users.id"))
    created_by = relationship("User", back_populates="students")

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # Foreign key reference to the student's nationality
    nationality_id = Column(Integer, ForeignKey("nationalities.id"))
    nationality = relationship("Nationality", back_populates="students")

    # Foreign key reference to the student's city
    city_id = Column(Integer, ForeignKey("cities.id"))
    city = relationship("City", back_populates="students")
    
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=True)
    country = relationship("Country", back_populates="students",)

    # Relationship to access the sessions associated with this student
    student_sessions = relationship('StudentSession', back_populates='student')
    
    # Relationship to access the student's education levels
    student_education_levels = relationship('StudentEducationLevel', back_populates='student')
    
    # Relationship to access the student's filieres
    student_filieres = relationship('StudentFiliere', back_populates='student')

    # Relationship to access the documents provided by the student
    student_documents_provided = relationship('StudentDocumentProvided', back_populates='student')

    # Relationship to StudentNotification for notifitions of this student
    notifications = relationship("StudentNotification", back_populates="student")

    # Relationship to Rating for ratings of this student
    ratings = relationship("Rating", back_populates="student")
    
    # Relationship to Interview for interview of this student
    interviews = relationship("Interview", back_populates="student")

    # Relationship to ActionHistory for actions history of this student
    actions_history = relationship("ActionHistory", back_populates="student")

    # Relationship to NotificationSettingUser for notifitions setting of this user
    notification_settings = relationship("NotificationSettingUser", back_populates="student")
    
    # Relationship to Payment model
    payments = relationship("Payment", back_populates="student")
    
    # Relationship to FavoriteFilter model
    favorite_filters = relationship("FavoriteFilter", back_populates="student")
        
    # Relationship to StudentResponse model
    responses = relationship("StudentResponse", back_populates="student")


    @property
    def age(self):
        if self.date_of_birth is None:
            return None
        today = date.today()
        age = today.year - self.date_of_birth.year
        # Adjust age if the birthday hasn't occurred yet this year
        if (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day):
            age -= 1
        return age

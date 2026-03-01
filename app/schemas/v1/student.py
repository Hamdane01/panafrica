from pydantic import BaseModel,Field,EmailStr,validator,root_validator
from app.models.v1.student import Gender
from datetime import date, datetime
from app.schemas.v1.user import *
from app.schemas.v1.city import City
from app.schemas.v1.nationality import Nationality
from app.schemas.v1.student_session import StudentSession
from typing import List,Optional
import re
# from app.schemas.v1.student_education_level import StudentEducationLevel
# from app.schemas.v1.student_document_provided import StudentDocumentProvided

#Base model representing a student with basic personal details.
class StudentBase(BaseModel):
    first_name: str = Field(..., min_length=3, description="The student's first name, must be at least 3 characters.")
    last_name: str = Field(..., min_length=3, description="The student's last name, must be at least 3 characters.")
    email: EmailStr = Field(..., description="The student's email address, validated as a proper email format.")
    phone: str = Field(..., pattern=r"^\+?[1-9][0-9]{7,14}$", description="The student's phone number, validated in E.164 format.")
    gender: Gender = Field(..., description="The student's gender, as defined by the Gender enum.")
    country_id: int = Field(..., gt=0, description="The ID of the student's country, must be greater than 0.")
    
   
#Input model for creating a new student. Inherits all fields from `StudentBase`.
class StudentCreate(StudentBase):
    password: str = Field(..., description="The password to be set for the student.")

    @validator('password')
    def validate_password(cls, value):
        if not value:
            raise ValueError('Password is required.')
        password_validator(value)  # Your custom validation function
        return value
    

# Input model for student details including personal information such as date of birth, identity number, and address.
class StudentInput(StudentBase):
    date_of_birth: date = Field(..., description="The person's date of birth (YYYY-MM-DD)")
    @validator('date_of_birth')
    def check_dob(cls, dob):
        """
        Validates the person's date of birth.

        Ensures:
            - The date is not in the future.
            - The person's age is between 17 and 60 years.
        """
        today = date.today()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        
        if dob > today:
            raise ValueError('Date of birth cannot be in the future.')
        if age < 17 or age > 60:
            raise ValueError('Invalid date of birth: The person cannot be younger than 17 or older than 60 years.')
        
        return dob

    birth_place: Optional[str] = Field(None, description="The place where the person was born (optional).")
    
    identity_number: str = Field(..., description="The person's identity number, must be 8-9 alphanumeric characters.")
    
    @validator('identity_number')
    def validate_identity_number(cls, v, values):
        """
        Validates the identity number.

        Ensures:
            - The identity number contains 8-9 alphanumeric characters.

        Raises:
            ValueError: If the identity number format is incorrect.
        """
        if not re.fullmatch(r'[A-Z0-9]+', v):
            raise ValueError('Invalid Identity number. Must be alphanumeric characters.') 
        return v

    expiry_date: Optional[date] = Field(None, description="The expiry date of the person's identification document (YYYY-MM-DD).")
    
    postal_code: Optional[str] = Field(None, description="The person's postal code (optional).")
    address: Optional[str] = Field(None, description="The person's home address (optional).")
    image: Optional[str] = Field(None, description="URL or path to the person's image (optional).")
    city_id: int = Field(..., gt=0, description="The ID of the city, must be greater than 0.")
    nationality_id: int = Field(..., gt=0, description="The ID of the person's nationality, must be greater than 0.")
    country_id: int = Field(..., gt=0, description="The ID of the person's country, must be greater than 0.")


#Input model for changing a student's password.
class StudentPasswordInput(BaseModel):
    old_password: str = Field(...,min_length=8, description="The student's current password.")
    new_password: str = Field(..., description="The new password to be set for the student.")

    @validator('new_password')
    def validate_password(cls, value):
        if not value:
            raise ValueError('Password is required.')
        password_validator(value)  # Your custom validation function
        return value

#Input model for searching students with various optional filters.
class SearchStudentsInput(BaseModel):
    search: Optional[str] = Field(default='', description="Search term to look up students by name or related fields.")
    gender: Optional[Gender] = Field(default=None, description="Filter students by gender.")
    country_id: Optional[int] = Field(default=None, description="Filter students by the ID of their country.")
    nationality_id: Optional[int] = Field(default=None, description="Filter students by the ID of their nationality.")
    city_id: Optional[int] = Field(default=None, description="Filter students by the ID of their city.")
    created_by_id: Optional[int] = Field(default=None, description="Filter students by the ID of the user who created their record.")
    school_site_id: Optional[int] = Field(
        default=None,
        description="ID of the school site to filter students by location"
    )
    filiere_id: Optional[int] = Field(
        default=None,
        description="ID of the filiere (program/field of study) to filter students by specialization"
    )

#Model representing a student with detailed information, including personal, address, and session details.
class Student(StudentBase):
    id: int
    date_of_birth: Optional[date] = Field(None, description="The student's date of birth (optional).")
    birth_place: Optional[str] = Field(None, description="The place where the student was born (optional).")
    identity_number: Optional[str] = Field(None, description="The student's identity number (optional).")
    expiry_date: Optional[date] = Field(None, description="Expiry date of the student's identity document (optional).")
    postal_code: Optional[str] = Field(None, description="The student's postal code (optional).")
    address: Optional[str] = Field(None, description="The student's home address (optional).")
    image: Optional[str] = Field(None, description="URL or path to the student's image (optional).")
    city_id: Optional[int] = Field(None, description="The ID of the city where the student lives (optional).")
    nationality_id: Optional[int] = Field(None, description="The ID of the student's nationality (optional).")
    is_active: Optional[bool] = Field(default=True, description="Indicates whether the student is active (default is True).")
    
    created_at: datetime = Field(..., description="The timestamp when the student was created.")
    updated_at: datetime = Field(..., description="The timestamp when the student was last updated.")
    created_by_id: Optional[int] = Field(None, description="The ID of the user who created the student record (optional).")
    created_by: Optional[User] = Field(None, description="The user who created the student record (optional).")
    city: Optional[City] = Field(None, description="The city object related to the student's `city_id` (optional).")
    country: Optional[Country] = Field(None, description="The country object related to the student's `country_id` (optional).")
    nationality: Optional[Nationality] = Field(None, description="The nationality object related to the student's `nationality_id` (optional).")
    student_sessions: List[StudentSession] = Field(..., description="A list of sessions associated with the student.")
    #student_education_levels: List[StudentEducationLevel] = Field(..., description="List of education levels associated with the student.")
    #student_documents_provided: List[StudentDocumentProvided] = Field(..., description="List of documents provided by the student.")

    class Config:
        from_attributes = True

class RegisterStudentResponse(BaseModel):
    confirmation_method: Optional[str] = None
    student: Student
   
class StudentToken(BaseModel):
    student: Student
    access_token: str
    refresh_token: str
    token_type: str
    
class CurrentUser(BaseModel):
    type: str
    user: Optional[User]=None
    student: Optional[Student]=None



class ForgetPasswordRequest(BaseModel):
    email: EmailStr
    role: str  # Accepts 'student' or 'user'


class SuccessResponse(BaseModel):
    message: str

class ResetPasswordRequest(BaseModel):
    token: str = Field(..., description="The password reset token.")
    role: str = Field(..., description="The role of the user ('student' or 'user').")
    new_password: str = Field(..., description="The new password.")
    @validator('new_password')
    def validate_password(cls, value):
        if not value:
            raise ValueError('Password is required.')
        password_validator(value)  # Your custom validation function
        return value
    
class confirmStudent(BaseModel):
    token: str = Field(..., description="The password reset token.")
    
class EmailRequest(BaseModel):
    email: str
    
class PhoneVerificationRequest(BaseModel):
    email: str
    code: str


class StudentEmailCheckResponse(BaseModel):
    registered: bool


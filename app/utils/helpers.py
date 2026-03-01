from sqlalchemy.orm import Session
from fastapi import HTTPException

import random
import datetime
from pydantic import EmailStr
from app.models.v1.user import User as UserModel
from app.models.v1.document_to_provide import DocumentToProvide as DocumentToProvideModel
from app.models.v1.domain import Domain as DomainModel
from app.models.v1.education_level import EducationLevel as EducationLevelModel
from app.models.v1.session import Session as SessionModel
from app.models.v1.filiere import Filiere as FiliereModel
from app.models.v1.student import Student as StudentModel
from app.models.v1.student_certificate import StudentCertificate as StudentCertificateModel
from app.models.v1.training_level import TrainingLevel as TrainingLevelModel
from app.schemas.v1 import user as user_schemas 

def user_email_exists(db: Session, email: EmailStr, exclude_id: int = None) -> bool:
    """
    Check if a user email exists in the database.

    Args:
        db (Session): The database session.
        email (EmailStr): The email address to check.
        exclude_id (int, optional): User ID to exclude from the check (default is None).

    Returns:
        bool: True if the email exists, False otherwise.
    """
    query = db.query(UserModel.id).filter(UserModel.email == email)
    
    if exclude_id:
        query = query.filter(UserModel.id != exclude_id)
    
    return db.query(query.exists()).scalar()

def get_user_by_email(db: Session, email: str):
    """
    Retrieve a user by their email address.

    This function fetches a user based on the provided email.

    Args:
        db (Session): The database session.
        email (str): The email of the user to be retrieved.

    Returns:
        UserModel: The UserModel object associated with the given email.

    Raises:
        HTTPException: If an error occurs during the operation.
    """
    try:
        user_by_email = db.query(UserModel).filter(UserModel.email == email).first()
        return user_by_email
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    

def user_has_role(user: user_schemas.User, category_permission_id: str) -> bool:
    """
    Check if a user has a specific role.
    """
    for role in user.roles:
        if role.category_permission_id == category_permission_id:
            return True
    return False
    

def training_level_order_exists(db: Session, order: int, exclude_id: int = None) -> bool:
    """
    Checks if a training level order exists, optionally excluding a specific ID.

    Args:
        db (Session): The database session for querying.
        order (int): The order of the training level to check.
        exclude_id (int, optional): The ID to exclude from the check.

    Returns:
        bool: True if the order exists, False otherwise.
    """
    query = db.query(TrainingLevelModel.id).filter(TrainingLevelModel.order == order)
    
    if exclude_id:
        query = query.filter(TrainingLevelModel.id != exclude_id)
    
    return db.query(query.exists()).scalar()
    
def document_to_provide_name_exists(db: Session, name: str, exclude_id: int = None) -> bool:
    # Create a query to check if a document with the provided name exists
    query = db.query(DocumentToProvideModel.id).filter(DocumentToProvideModel.name == name)
    
    # If an ID is provided for exclusion (during update), exclude that document from the check
    if exclude_id:
        query = query.filter(DocumentToProvideModel.id != exclude_id)
    
    # Return True if a document with the same name exists, otherwise False
    return db.query(query.exists()).scalar()

def domain_name_exists(db: Session, name: str, exclude_id: int = None) -> bool:
    # Check if a domain with the given name exists
    query = db.query(DomainModel.id).filter(DomainModel.name == name)
    
    # Exclude a specific domain if provided
    if exclude_id:
        query = query.filter(DomainModel.id != exclude_id)
    
    return db.query(query.exists()).scalar()  # Return True if exists

def education_level_order_exists(db: Session, order: int, exclude_id: int = None) -> bool:
    # Query the database for an education level with the specified order
    query = db.query(EducationLevelModel.id).filter(EducationLevelModel.order == order)
    
    # If an exclude_id is provided, filter out that specific education level from the query
    if exclude_id:
        query = query.filter(EducationLevelModel.id != exclude_id)
    
    # Check if any education level with the specified order exists and return the result
    return db.query(query.exists()).scalar()

# Function to check if a session name already exists
def session_name_exists(db: Session, name: str, exclude_id: int = None) -> bool:
   
    query = db.query(SessionModel.id).filter(SessionModel.name == name)
    
    if exclude_id:
        query = query.filter(SessionModel.id != exclude_id)
    
    return db.query(query.exists()).scalar()


def filiere_code_exists(db: Session, code: str, exclude_id: int = None) -> bool:
   
    query = db.query(FiliereModel.id).filter(FiliereModel.code == code)

    # If exclude_id is provided, filter it out from the results
    if exclude_id:
        query = query.filter(FiliereModel.id != exclude_id)

    # Return whether the query exists
    return db.query(query.exists()).scalar()


def student_email_exists(db: Session, email: EmailStr, exclude_id: int = None) -> bool:
    """
    Checks if a student email exists in the database. Optionally, an ID can be provided
    to exclude a specific student from the check (useful when updating a student record).

    Args:
        db (Session): The database session for querying.
        email (EmailStr): The email to check for existence.
        exclude_id (int, optional): If provided, the student with this ID will be excluded from the check.

    Returns:
        bool: True if the email exists (excluding the specified ID if provided), otherwise False.
    """
    query = db.query(StudentModel.id).filter(StudentModel.email == email)

    if exclude_id:
        query = query.filter(StudentModel.id != exclude_id)

    return db.query(query.exists()).scalar()


    
def generate_receipt_number():
    # Use current timestamp and a random number for uniqueness
    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    random_number = random.randint(1000, 9999)
    return f"REC-{timestamp}-{random_number}"

def generate_certificate_number(db_session, prefix="CERT"):
    # Query the last certificate number, assuming the format is "CERT-0001", "CERT-0002", etc.
    last_certificate = db_session.query(StudentCertificateModel).order_by(StudentCertificateModel.certificate_number.desc()).first()

    if last_certificate and last_certificate.certificate_number.startswith(prefix):
        # Extract the numeric part from the last certificate (e.g., "0001") and increment it
        last_number = int(last_certificate.certificate_number.split('-')[-1])
        new_number = last_number + 1
    else:
        # Start from 1 if no certificates exist
        new_number = 1

    # Format the number as a zero-padded 4-digit string (e.g., "0001")
    return f"{prefix}-{new_number:04d}"

def draw_wrapped_text_centered(p, text, y, max_width, line_height, page_width):
    words = text.split(" ")
    lines = []
    current_line = []

    font_name = "Helvetica-Italic"
    font_size = 10

    # Split text into lines that fit within max_width
    for word in words:
        current_line.append(word)
        line_text = " ".join(current_line)
        if p.stringWidth(line_text, font_name, font_size) > max_width:
            current_line.pop()
            lines.append(" ".join(current_line))
            current_line = [word]

    if current_line:
        lines.append(" ".join(current_line))

    # Draw each line centered on the page
    for line in lines:
        line_width = p.stringWidth(line, font_name, font_size)
        x_position = (page_width - line_width) / 2
        p.setFont(font_name, font_size)
        p.drawString(x_position, y, line)
        y -= line_height


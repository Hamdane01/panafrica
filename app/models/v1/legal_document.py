from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SqlEnum
from sqlalchemy.sql import func
from app.utils.database import Base
from enum import Enum

class LegalAudience(str, Enum):
    """
    Enumeration defining the target audience for legal documents.

    Attributes:
        school (str): Document intended for schools.
        student (str): Document intended for students.
    """
    school = "school"
    student = "student"


class LegalType(str, Enum):
    """
    Enumeration defining the type of legal document.

    Attributes:
        terms (str): Terms and Conditions.
        privacy (str): Privacy Policy.
    """
    terms = "terms"
    privacy = "privacy"


class LegalDocument(Base):
    """
    SQLAlchemy model representing a legal document intended for users of the platform
    (students or schools), such as Terms and Conditions or Privacy Policy.

    Attributes:
        id (int): Unique identifier of the document.
        type (LegalType): The type of legal document ('terms' or 'privacy').
        audience (LegalAudience): The target audience ('student' or 'school').
        content (str): The full text content of the document.
        version (str): The version of the document (e.g., '1.0').
        updated_at (datetime): Timestamp of the last update to the document.
    """
    __tablename__ = "legal_documents"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(SqlEnum(LegalType), nullable=False)
    audience = Column(SqlEnum(LegalAudience), nullable=False)
    content = Column(Text, nullable=False)
    version = Column(String(10), default="1.0")
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())



from sqlalchemy import Column, Integer, String, Float, Enum as SqlEnum,ForeignKey,DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.utils.database import Base
from enum import Enum

# Enums for category and applicability
class Category(Enum):
    """Defines the types of fees that can be assigned."""
    registration = "Registration"

class ApplicableTo(Enum):
    """Indicates the entities that the fee can apply to."""
    student = "Student"
    school = "School"
    
class FeePaymentStatus(Enum):
    paid = "Paid"
    partial = "Partial"
    unpaid = "Unpaid"

# SQLAlchemy Fee model definition
class Fee(Base):
    """Model representing a fee that can be associated with students or schools."""
    
    __tablename__ = "fees"

    id = Column(Integer, primary_key=True, index=True, doc="Primary key ID of the fee.")
    name = Column(String, doc="Name of the fee.")
    category = Column(SqlEnum(Category), nullable=False, doc="Category of the fee (e.g., Registration).")
    amount = Column(Float, doc="Monetary amount of the fee, must be positive.")
    description = Column(String, nullable=True, doc="Optional description of the fee.")
    applicable_to = Column(SqlEnum(ApplicableTo), doc="Defines whether fee applies to students or schools.")

    # Foreign key reference to the associated session
    session_id = Column(Integer, ForeignKey("sessions.id"), doc="Foreign key linking fee to a session.")
    session = relationship("Session", back_populates="fees", doc="Session associated with the fee.")

    # Relationship to Payment model
    payments = relationship("Payment", back_populates="fee", doc="List of payments made toward this fee.")

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

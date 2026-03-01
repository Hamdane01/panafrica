from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum as SqlEnum, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from enum import Enum
from app.utils.database import Base

# Enum class representing the possible statuses of a request
class RequestStatus(Enum):
    PENDING = "Pending"  # Request is pending approval
    APPROVED = "Approved"  # Request has been approved
    REJECTED = "Rejected"  # Request has been rejected

# Enum class representing the possible types of requests
class RequestType(Enum):
    ADD = "Add"  # Request to add an entity
    UPDATE = "Update"  # Request to update an entity
    DELETE = "Delete"  # Request to delete an entity
    CANCEL_FINAL_CHOICE ="Cancel Final Choice"
    REJECT ="Reject"
    REJECTED_REGISTRATION ="Reject Registration"
    DISABLE ="Disable"
    ACTIVE ="Active"

# Enum class representing the possible entity types in the system
class EntityType(Enum):
    SCHOOL_SITE = "School Site"  # Request is related to a school site entity
    FILIERE = "Filiere"  # Request is related to a filiere (field of study)
    ACCESS_CONDITION = "Access Condition"  # Request is related to an access condition
    REGISTRATION_REQUEST = "Registration Request"
    

# Request model to store details of a request made by a user
class Request(Base):
    __tablename__ = "requests"

    id = Column(Integer, primary_key=True, index=True)  # Primary key ID of the request
    entity_type = Column(SqlEnum(EntityType), nullable=False)  # Type of the entity (e.g., school site, filiere)
    request_type = Column(SqlEnum(RequestType), nullable=False)  # Type of request (add, update, delete)
    status = Column(SqlEnum(RequestStatus), default=RequestStatus.PENDING)  # Current status of the request
    entity_id = Column(Integer, nullable=True)  # ID of the entity being affected, nullable if 'Add' request
    data = Column(JSON, nullable=False)  # JSON field to store data of the request (e.g., added/updated entity data)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # User ID of the request creator
    created_by_student_id = Column(Integer, ForeignKey("students.id"), nullable=True)  # Student ID of the request creator
    validated_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # User ID of the approver/validator
    created_at = Column(DateTime, default=datetime.utcnow)  # Timestamp of request creation
    validated_at = Column(DateTime, nullable=True)  # Timestamp when the request was validated
    
    # Reason for rejection (nullable, only used when status is 'Rejected')
    rejection_reason = Column(String, nullable=True)
    
    motif_id = Column(Integer, ForeignKey('motifs.id'), nullable=True)  # Reference to the reason for rejection
    motif = relationship("Motif", foreign_keys=[motif_id], back_populates="requests")  # Specify the foreign key for 'motif'

    # Relationship to the User table for the request creator (requester)
    created_by = relationship("User", foreign_keys=[created_by_id])
    
    # Relationship to the Student table for the request creator (requester)
    created_by_student= relationship("Student", foreign_keys=[created_by_student_id])
    
    # Relationship to the User table for the user who validated the request
    validated_by = relationship("User", foreign_keys=[validated_by_id])
    
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey,Enum as SqlEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.utils.database import Base
from enum import Enum

class ActionType(str, Enum):
    create = "Create"
    update = "Update"
    delete = "delete"
    view = "view"

class Entity(str, Enum):
    permission = "Permission"
    role = "Role"
    role_permission = "Role Permission"
    user = "User"
    user_permission = "User Permission"
    country = "Country"
    city = "City"
    school = "School"
    domain = "Domain"
    education_level = "Education level"
    training_level = "Training level"
    filiere = "Filiere"
    session = "Session"
    setting = "Setting"
    filiere_school_site_session = "Filiere School Site Session"
    access_condition = "Access condition"
    access_condition_domain = "Access condition domain"
    filiere_school_site_session_access_condition = "Filiere School Site Session Access condition"
    nationality = "Nationality"
    student = "Student"
    student_session = "Student Session"
    notification = "Notification"
    user_notification = "User Notification"
    student_notification = "Student Notification"
    student_education_level = "Student education level"
    document_to_provide = "Document to provide"
    student_document_provided = "Student document provided"
    student_filiere = "Student Filiere"
    certificate = "Certificate"
    student_certificate = "Student Certificate"
    rating = "Rating"
    contact_message = "Contact Message"
    fee = "Fee"
    payment = "Payment"
    website_image = "WebSite Image"
    gallery = "Gallery"
    student_statistics = "Student_statistics"
    registration_statistics = "Gallery"


class ActionHistory(Base):
    __tablename__ = "actions_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # The user performing the action
    student_id = Column(Integer, ForeignKey("students.id"), nullable=True)  # The student related to the action, if applicable
    action_type = Column(SqlEnum(ActionType), nullable=False)  # e.g., "create", "update", "delete"
    entity = Column(SqlEnum(Entity), nullable=False)       # e.g., "Payment", "User"
    entity_id = Column(Integer, nullable=True)    # ID of the entity acted upon
    details = Column(String, nullable=True)       # Additional details or JSON-encoded data

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="actions_history")  # Links to the User model
    student = relationship("Student", back_populates="actions_history")  # Links to the Student model

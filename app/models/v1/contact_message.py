from sqlalchemy import Column, Integer, String, DateTime
from app.utils.database import Base
from sqlalchemy.sql import func

class ContactMessage(Base):
    __tablename__ = "contact_messages"

    # Unique identifier for each contact
    id = Column(Integer, primary_key=True, index=True)

    # First name of the contact
    name = Column(String(255), nullable=False)   
    
    # Email address of the contact
    email = Column(String(191), nullable=False)

    # Phone number of the contact
    phone = Column(String(191), nullable=False)

    # object of the contact
    object = Column(String(100), nullable=False)

    # message of the contact
    message = Column(String(500), nullable=False)

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
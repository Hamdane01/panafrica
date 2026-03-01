from sqlalchemy import Column, Integer, DateTime, String, ForeignKey, Enum as SqlEnum
from sqlalchemy.orm import relationship
from app.utils.database import Base
from sqlalchemy.sql import func
from enum import Enum

class InterviewStatus(Enum):
    pending = "Pending"
    scheduled = "Scheduled"
    completed = "Completed"

class Interview(Base):
    """
    SQLAlchemy model for the 'Interview' table.
    """
    __tablename__ = 'interviews'

    id = Column(Integer, primary_key=True, index=True, doc="Unique identifier for the interview record.")
    student_id = Column(Integer, ForeignKey('students.id'), nullable=False, doc="Reference to the student's ID.")
    
    scheduled_time = Column(DateTime, nullable=True, doc="The scheduled time for the interview.")
    status = Column(SqlEnum(InterviewStatus), default=InterviewStatus.pending, doc="Status of the interview (Pending, Scheduled, Completed).")
    session_id = Column(Integer, ForeignKey('sessions.id'), nullable=False, doc="Reference to the session's ID.")
    scheduled_by_id = Column(Integer, ForeignKey('users.id') ,nullable=True, doc="Reference to the User's ID. who scheduled interview")
    
    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now(), doc="Record creation timestamp")
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), doc="Record last updated timestamp")

    student = relationship("Student", back_populates="interviews")
    session = relationship("Session", back_populates="interviews")
    scheduled_by = relationship("User", back_populates="interviews")

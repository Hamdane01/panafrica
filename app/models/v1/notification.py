from sqlalchemy import Column, Integer, String, DateTime,ForeignKey,Enum as SqlEnum,JSON
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.v1.student_notification import StudentNotification

from enum import Enum

class NotificationType(str, Enum):
    all = "All"
    student = "Student"
    user = "User"

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)  # The title of the notification
    message = Column(String(500), nullable=False)  # The content of the notification message
    variables = Column(JSON, nullable=True) 

    notification_type = Column(SqlEnum(NotificationType), nullable=True) # type of notification 

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now())  # Timestamp for when the record was created
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())  # Timestamp for when the record was last updated

    sent_at = Column(DateTime, nullable=True)  # Timestamp for when the notification was sent
    sent_by_id = Column(Integer, ForeignKey("users.id"))  # Foreign key referencing the user who sent the notification
    sent_by = relationship("User", back_populates="notifications_sent")  # Relationship to the User model

    # Relationships for tracking read status
    user_notifications = relationship("UserNotification", back_populates="notification")

    # Relationships for tracking read status
    student_notifications = relationship("StudentNotification", back_populates="notification")


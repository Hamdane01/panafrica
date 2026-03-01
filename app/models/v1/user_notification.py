from sqlalchemy import Column, Integer, Boolean, DateTime,ForeignKey
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.v1.notification import Notification

class UserNotification(Base):
    __tablename__ = "user_notifications"
    
    id = Column(Integer, primary_key=True, index=True)  # Unique identifier for each user notification
    user_id = Column(Integer, ForeignKey("users.id"))  # Foreign key referencing the user who received the notification
    notification_id = Column(Integer, ForeignKey("notifications.id"))  # Foreign key referencing the associated notification
    is_read = Column(Boolean, default=False)  # Indicates whether the notification has been read by the user
    read_at = Column(DateTime, nullable=True)  # Timestamp for when the notification was read

    user = relationship("User", back_populates="notifications")  # Relationship to the User model
    notification = relationship("Notification", back_populates="user_notifications")  # Relationship to the Notification model

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now())  # Timestamp for when the record was created
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())  # Timestamp for when the record was last updated
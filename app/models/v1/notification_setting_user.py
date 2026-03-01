from sqlalchemy import Column, Integer, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.utils.database import Base

class NotificationSettingUser(Base):
    __tablename__ = "notification_setting_users"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=True)
    notification_setting_id = Column(Integer, ForeignKey("notification_settings.id"), nullable=False)
    enable_email = Column(Boolean, nullable=True)  # Null means use default
    enable_sms = Column(Boolean, nullable=True)
    enable_push = Column(Boolean, nullable=True)

    notification_setting = relationship("NotificationSetting", back_populates="user_settings")
    user = relationship("User", back_populates="notification_settings")
    student = relationship("Student", back_populates="notification_settings")
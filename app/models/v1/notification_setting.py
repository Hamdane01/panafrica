from sqlalchemy import Column, Integer, Boolean, ForeignKey,String, Enum as sqlEnum
from sqlalchemy.orm import relationship
from app.utils.database import Base
from enum import Enum

class NotificationFor(Enum):
    ALL = "all"
    STUDENT = "student"
    SCHOOL = "school"
    ADMINTLS = "admin_tls"
    AGENTTLS = "agent_tls"

class NotificationSetting(Base):
    __tablename__ = "notification_settings"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)  # e.g., "new_registration"
    description = Column(String, nullable=True)         # Optional description
    default_enable_email = Column(Boolean, default=True)
    default_enable_sms = Column(Boolean, default=False)
    default_enable_push = Column(Boolean, default=True)
    icon = Column(String, nullable=True)  # Optional icon for UI representation
    for_student = Column(Boolean, default=False)
    for_school = Column(Boolean, default=False)
    for_admin = Column(Boolean, default=False)
    for_agent = Column(Boolean, default=False)

    user_settings = relationship("NotificationSettingUser", back_populates="notification_setting")



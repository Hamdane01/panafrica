from pydantic import BaseModel
from typing import Optional
from app.schemas.v1.notification_setting import *
from app.schemas.v1.student import Student
from app.schemas.v1.user import User


class NotificationSettingUserBase(BaseModel):
    notification_setting_id: Optional[int]
    enable_email: Optional[bool]
    enable_sms: Optional[bool]
    enable_push: Optional[bool]

class NotificationSettingUser(NotificationSettingUserBase):
    id: Optional[int]=None
    user_id: Optional[int]=None
    student_id:Optional[int]=None
    notification_setting:NotificationSetting
    user:Optional[User]=None
    student:Optional[Student]=None

    class Config:
        from_attributes = True

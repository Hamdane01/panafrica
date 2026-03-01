from pydantic import BaseModel,Field
from typing import Optional

class NotificationSettingBase(BaseModel):
    name: str
    description: str
    default_enable_email: Optional[bool]=False
    default_enable_sms: Optional[bool]=False
    default_enable_push: Optional[bool]=False
    icon:  Optional[str]=None


class NotificationSettingInput(NotificationSettingBase):
    pass


class NotificationSetting(NotificationSettingBase):
    id: int

    class Config:
        from_attributes = True
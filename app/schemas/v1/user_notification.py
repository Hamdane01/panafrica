from pydantic import BaseModel
from typing import List,Optional
from datetime import datetime
from app.schemas.v1.user import User

class UserNotificationBase(BaseModel):
    user_id: Optional[int]= None  # The ID of the user.
    notification_id: int  # The ID of the notification.
    is_read: bool  # Indicates if the notification has been read.
    read_at: Optional[datetime] = None  # Time the notification was read (if applicable).

class UserNotification(UserNotificationBase):
    id: int  # Unique ID for the user notification.
    created_at: datetime  # When the user notification was created.
    updated_at: datetime  # When the user notification was last updated.
    user: Optional[User] = None  # The user associated with the notification.
    
    class Config:
        from_attributes = True  # Enable ORM mode for compatibility with SQLAlchemy.
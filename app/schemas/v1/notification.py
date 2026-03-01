from pydantic import BaseModel,Field
from datetime import datetime
from app.models.v1.notification import NotificationType
from typing import List,Optional,Dict, Any

from app.schemas.v1.user import *
from app.schemas.v1.user_notification import *
from app.schemas.v1.student_notification import *

class NotificationBase(BaseModel):
    title: str = Field(..., title="Notification Title", min_length=3, max_length=100, description="The title of the notification, limited to 100 characters.")
    message: str = Field(..., title="Notification Message", min_length=3, max_length=500, description="The content of the notification message, limited to 500 characters.")
    notification_type: Optional[NotificationType] = None  # The type of notification.
    #sent_by_id: Optional[int] = Field(None)  # ID of the sender (must be greater than 0).

class NotificationCreate(NotificationBase):
    role_ids: Optional[List[int]] = None  # List of role IDs.
    user_ids: Optional[List[int]] = None  # List of user IDs.
    student_ids: Optional[List[int]] = None  # List of student IDs.
    
class Notification(NotificationBase):
    id: int  # Unique ID for the notification.
    variables: Optional[Dict[str, Any]] = None
    created_at: datetime  # When the notification was created.
    updated_at: datetime  # When the notification was last updated.
    sent_at: datetime  # When the notification was sent.
    sent_by: Optional[User] = None  # The user who sent the notification.
    user_notifications: Optional[List[UserNotification]] = None  # List of related user notifications.
    student_notifications: Optional[List[StudentNotification]] = None  # List of related student notifications.

    class Config:
        from_attributes = True # Enable ORM mode for compatibility with SQLAlchemy.
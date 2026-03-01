from pydantic import BaseModel
from typing import List,Optional
from datetime import datetime
from app.schemas.v1.student import Student

class StudentNotificationBase(BaseModel):
    student_id: int  # The ID of the student.
    notification_id: int  # The ID of the notification.
    is_read: bool  # Indicates if the notification has been read.
    read_at: Optional[datetime] = None  # Time the notification was read (if applicable).

class StudentNotification(StudentNotificationBase):
    id: int  # Unique ID for the student notification.
    created_at: datetime  # When the student notification was created.
    updated_at: datetime  # When the student notification was last updated.
    student: Student  # The student associated with the notification.
    
    class Config:
        from_attributes = True  # Enable ORM mode for compatibility with SQLAlchemy.
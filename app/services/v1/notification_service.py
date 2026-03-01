from sqlalchemy.orm import Session
from sqlalchemy import desc
from fastapi import HTTPException, BackgroundTasks
from app.schemas.v1 import notification as notification_schemas
from app.schemas.v1 import user as user_schemas
from app.models.v1.notification import Notification as NotificationModel
from app.models.v1.notification import NotificationType
from app.models.v1.user import User as UserModel
from app.models.v1.student import Student as StudentModel
from app.models.v1.user_role import *
from app.models.v1.user_notification import UserNotification as UserNotificationModel
from app.models.v1.student_notification import StudentNotification as StudentNotificationModel
from app.utils.mail_sms import send_email
try:
    from app.utils.logger import logger
except ModuleNotFoundError:
    import logging
    logger = logging.getLogger(__name__)
from sqlalchemy.sql import func
from typing import List


 


def create_notification(
    db: Session, 
    notification: notification_schemas.NotificationCreate, 
    student_ids: List[int] = [],
    current_user: user_schemas.User = None,
    ):
    """
    Create a new notification in the database
    
    Args:
        db: Database session
        notification: Notification data
        current_user: User who sent the notification
    
    Returns:
        The newly created notification
    """
    new_notification = NotificationModel(
        title=notification.title,
        message=notification.message,
        notification_type=notification.notification_type,
        sent_by_id=current_user.id if current_user else None,
        sent_at=func.now()
    )
    db.add(new_notification)
    db.commit()
    db.refresh(new_notification)
    
    logger.info(f"Created notification ID={new_notification.id} (type={notification.notification_type}) for {len(student_ids)} students")
    
    for student_id in student_ids:
        try:
            student_notification = StudentNotificationModel(student_id=student_id, notification_id=new_notification.id)
            db.add(student_notification)
            logger.debug(f"Linked notification {new_notification.id} to student {student_id}")
        except Exception as e:
            logger.error(f"Failed to link notification {new_notification.id} to student {student_id}: {str(e)}", exc_info=True)
    db.commit()
    
    logger.info(f"Completed processing notification ID={new_notification.id}")
    
    return new_notification


def send_notification(db: Session, notification: notification_schemas.NotificationCreate,background_tasks: BackgroundTasks,current_user:user_schemas.User=None):

    try:
        
        if not notification.user_ids and not notification.student_ids:
            raise HTTPException(status_code=400, detail="Please choose at least one student or user.")

        # Create a new notification entry in the database
        new_notification = create_notification(db, notification, current_user)

       # Assign the notification type
        notification_type = notification.notification_type
        
        # Determine the recipients based on user IDs, role IDs, or student IDs
        if notification.user_ids:
            # Fetch users based on specific user IDs
            users = db.query(UserModel).filter(UserModel.id.in_(notification.user_ids)).all()
            for user in users:
                # Create and save user-specific notification
                user_notification = UserNotificationModel(user_id=user.id, notification_id=new_notification.id)
                db.add(user_notification)
                # Send an email asynchronously using background tasks
                send_email( user.email, new_notification.title, new_notification.message)

        if notification.student_ids:
            # Fetch students based on specific student IDs
            students = db.query(StudentModel).filter(StudentModel.id.in_(notification.student_ids)).all()
            for student in students:
                # Create and save student-specific notification
                student_notification = StudentNotificationModel(student_id=student.id, notification_id=new_notification.id)
                db.add(student_notification)
                db.commit()
                # Send an email asynchronously using background tasks
                send_email(student.email, new_notification.title, new_notification.message)
        # elif notification.role_ids:
        #     # Fetch users based on their roles
        #     users = db.query(UserModel).join(user_roles).filter(user_roles.c.role_id.in_(notification.role_ids)).all()
        # elif notification_type == NotificationType.all:
        #     # If the notification is meant for all users and students
        #     users = db.query(UserModel).all()
        #     students = db.query(StudentModel).all()
        # elif notification_type == NotificationType.user:
        #     # If the notification is meant for all users
        #     users = db.query(UserModel).all()
        # elif notification_type == NotificationType.student:
        #     # If the notification is meant for all students
        #     students = db.query(StudentModel).all()
        
    
        

        # Commit the transaction to save notifications
        db.commit()
        return new_notification  # Return the newly created notification
    
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

def  get_user_notifications(db: Session, user_id: int, search: str):
    try:
        # Query notifications associated with the user by joining UserNotificationModel
        query = db.query(NotificationModel)
        if search:
            query =query.filter((NotificationModel.title.ilike(f"%{search}%"))
                                | (NotificationModel.message.ilike(f"%{search}%")))
        notifications = query.join(UserNotificationModel).filter(UserNotificationModel.user_id==user_id).order_by(desc(NotificationModel.created_at)).all()
        return notifications
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))

def  get_student_notifications(db: Session, student_id: int, search: str):
    try:
        # Query notifications associated with the student by joining StudentNotificationModel
        query = db.query(NotificationModel)
        if search:
            query =query.filter((NotificationModel.title.ilike(f"%{search}%"))
                                | (NotificationModel.message.ilike(f"%{search}%")))
        notifications = query.join(StudentNotificationModel).filter(StudentNotificationModel.student_id==student_id).order_by(desc(NotificationModel.created_at)).all()
        return notifications
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))
    
def  get_notifications(db: Session):
    try:
        # Query all notifications from the NotificationModel table
        notifications = db.query(NotificationModel).order_by(desc(NotificationModel.created_at)).all()
        return notifications  # Return the retrieved notifications
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))
    
    
def get_sent_notifications(db: Session, search:str):
    try:
        # Query notifications where the sent_by_id matches the provided value
        query = db.query(NotificationModel)
        if search:
            query =query.filter((NotificationModel.title.ilike(f"%{search}%"))
                                | (NotificationModel.message.ilike(f"%{search}%")))
            
        notifications = query.filter(NotificationModel.sent_by_id != None) \
                          .order_by(desc(NotificationModel.created_at)).all()
        return notifications  # Return the retrieved notifications
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))
    
    
    
def get_notifications_by_send_by_id(db: Session, sent_by_id: int):
    try:
        # Query notifications where the sent_by_id matches the provided value
        notifications = db.query(NotificationModel) \
                          .filter(NotificationModel.sent_by_id == sent_by_id) \
                          .order_by(desc(NotificationModel.created_at)).all()
        return notifications  # Return the retrieved notifications
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))

def  get_unread_user_notifications(db: Session, user_id: int, search:str):
    try:
        # Query unread notifications by joining NotificationModel and UserNotificationModel
        query = db.query(NotificationModel)
        if search:
            query =query.filter((NotificationModel.title.ilike(f"%{search}%"))
                                | (NotificationModel.message.ilike(f"%{search}%")))
        unread_notifications = query.join(UserNotificationModel) \
                                 .filter(
                                     UserNotificationModel.user_id == user_id, 
                                     UserNotificationModel.is_read == False  # Filter for unread notifications
                                 ) \
                                 .order_by(desc(NotificationModel.created_at)).all()
        return unread_notifications  # Return the list of unread notifications
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback any uncommitted changes in case of an error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception with the error message
    
def  get_unread_student_notifications(db: Session, student_id: int, search:str):
    try:
       # Query unread notifications by joining NotificationModel and StudentNotificationModel
        query = db.query(NotificationModel)
        if search:
            query =query.filter((NotificationModel.title.ilike(f"%{search}%"))
                                | (NotificationModel.message.ilike(f"%{search}%")))
        unread_notifications = query.join(StudentNotificationModel) \
                                 .filter(
                                     StudentNotificationModel.student_id == student_id, 
                                     StudentNotificationModel.is_read == False  # Filter for unread notifications
                                 ) \
                                 .order_by(desc(NotificationModel.created_at)).all()
        return unread_notifications  # Return the list of unread notifications
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))
    

def  get_read_user_notifications(db: Session, user_id: int, search:str):
    try:
        # Query read notifications by joining NotificationModel and UserNotificationModel
        query = db.query(NotificationModel)
        if search:
            query =query.filter((NotificationModel.title.ilike(f"%{search}%"))
                                | (NotificationModel.message.ilike(f"%{search}%")))
        read_notifications = query.join(UserNotificationModel) \
                                 .filter(
                                     UserNotificationModel.user_id == user_id, 
                                     UserNotificationModel.is_read == True  # Filter for read notifications
                                 ) \
                                 .order_by(desc(NotificationModel.created_at)).all()
        return read_notifications  # Return the list of read notifications
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback any uncommitted changes in case of an error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception with the error message
    
def  get_read_student_notifications(db: Session, student_id: int, search:str):
    try:
       # Query read notifications by joining NotificationModel and StudentNotificationModel
        query = db.query(NotificationModel)
        if search:
            query =query.filter((NotificationModel.title.ilike(f"%{search}%"))
                                | (NotificationModel.message.ilike(f"%{search}%")))
        read_notifications = query.join(StudentNotificationModel) \
                                 .filter(
                                     StudentNotificationModel.student_id == student_id, 
                                     StudentNotificationModel.is_read == True  # Filter for read notifications
                                 ) \
                                 .order_by(desc(NotificationModel.created_at)).all()
        return read_notifications  # Return the list of read notifications
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def mark_user_notification_read(db: Session, user_notification_id: int):
    try:
         # Query the UserNotificationModel by its ID
        user_notification = db.query(UserNotificationModel) \
                              .filter(UserNotificationModel.id == user_notification_id) \
                              .first()
    
        # Check if the user notification exists
        if not user_notification:
            raise HTTPException(status_code=404, detail="Notification not found")  # Return 404 if not found
        
        # Check if the notification is already read
        if user_notification.is_read:
            raise HTTPException(status_code=400, detail="Notification already read")  # Return 400 if already read

        # Mark the notification as read and set the read_at timestamp
        user_notification.is_read = True
        user_notification.read_at = func.now()
    
        # Commit the changes to the database and refresh the instance
        db.commit()
        db.refresh(user_notification)
        return user_notification.notification  # Return the associated notification
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))
    
def mark_student_notification_read(db: Session, student_notification_id: int):
    try:
        # Query the StudentNotificationModel by its ID
        student_notification = db.query(StudentNotificationModel) \
                                 .filter(StudentNotificationModel.id == student_notification_id) \
                                 .first()
    
        # Check if the student notification exists
        if not student_notification:
            raise HTTPException(status_code=404, detail="Notification not found")  # Return 404 if not found
        
        # Check if the notification is already read
        if student_notification.is_read:
            raise HTTPException(status_code=400, detail="Notification already read")  # Return 400 if already read

        # Mark the notification as read and set the read_at timestamp
        student_notification.is_read = True
        student_notification.read_at = func.now()
    
        # Commit the changes to the database and refresh the instance
        db.commit()
        db.refresh(student_notification)
        return student_notification.notification  # Return the associated notification
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))
    

def mark_all_user_notification_read(db: Session, user_id: int):
    try:
       # Fetch user notifications that are already marked as read
        user_notifications = db.query(UserNotificationModel).filter(
            UserNotificationModel.user_id == user_id,
            UserNotificationModel.is_read == True
        ).all()

        # If all notifications are already read, raise a 404 error
        if not user_notifications:
            raise HTTPException(status_code=404, detail="All notifications already read")

        # Update unread notifications, setting is_read to True and read_at to the current timestamp
        db.query(UserNotificationModel).filter(
            UserNotificationModel.user_id == user_id,
            UserNotificationModel.is_read == False  # Only update unread notifications
        ).update(
            {UserNotificationModel.is_read: True, UserNotificationModel.read_at: func.now()},
            synchronize_session=False  # Avoid unnecessary session synchronization
        )

        # Commit the changes to the database
        db.commit()

        # Fetch all notifications for the user, including the newly read ones
        notifications = db.query(NotificationModel).join(UserNotificationModel).filter(
            UserNotificationModel.user_id == user_id
        ).order_by(desc(NotificationModel.created_at)).all()

        return notifications  # Return the updated list of notifications
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))
    
def mark_all_student_notification_read(db: Session, student_id: int):
    try:
        # Fetch student notifications that are already marked as read
        student_notifications = db.query(StudentNotificationModel).filter(
            StudentNotificationModel.student_id == student_id,
            StudentNotificationModel.is_read == True
        ).all()

        # If all notifications are already read, raise a 404 error
        if not student_notifications:
            raise HTTPException(status_code=404, detail="All notifications already read")

        # Update unread notifications, setting is_read to True and read_at to the current timestamp
        db.query(StudentNotificationModel).filter(
            StudentNotificationModel.student_id == student_id,
            StudentNotificationModel.is_read == False  # Only update unread notifications
        ).update(
            {StudentNotificationModel.is_read: True, StudentNotificationModel.read_at: func.now()},
            synchronize_session=False  # Avoid unnecessary session synchronization
        )

        # Commit the changes to the database
        db.commit()

        # Fetch all notifications for the student, including the newly read ones
        notifications = db.query(NotificationModel).join(StudentNotificationModel).filter(
            StudentNotificationModel.student_id == student_id
        ).order_by(desc(NotificationModel.created_at)).all()

        return notifications  # Return the updated list of notifications
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))
    
def delete_notification(db: Session, notification_id: int):
    try:
        # Query the user notification by id and check if it's read
        user_notification = db.query(UserNotificationModel).filter(
            UserNotificationModel.notification_id == notification_id,
            UserNotificationModel.is_read == True
        ).first()

         # Query the student notification by id and check if it's read
        student_notification = db.query(StudentNotificationModel).filter(
            StudentNotificationModel.notification_id == notification_id,
            StudentNotificationModel.is_read == True
        ).first()
    
        # If the notification doesn't exist or has been read, raise an exception
        if user_notification or student_notification:
            raise HTTPException(status_code=404, detail="Notification already read")
        
        notification = db.query(NotificationModel).filter(NotificationModel.id == notification_id).first()
    
        # Delete the notification
        db.delete(notification)
        db.commit()

        return True

    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))

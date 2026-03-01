from sqlalchemy.orm import Session
from sqlalchemy import asc, desc, and_, cast, String
from sqlalchemy.sql import func
from fastapi import HTTPException
from app.schemas.v1 import interview as interview_schemas
from app.schemas.v1 import user as user_schemas
from app.models.v1.student import Student as StudentModel
from app.models.v1.setting import Setting as SettingModel
from app.models.v1.student_filiere import Etat, StudentFiliere as StudentFiliereModel
from app.models.v1.interview import InterviewStatus, Interview as InterviewModel
from app.models.v1.notification_setting import (
    NotificationSetting as NotificationSettingModel,
)
from app.models.v1.student_notification import (
    StudentNotification as StudentNotificationModel,
)
from app.models.v1.notification import Notification as NotificationModel
from typing import Optional
from app.utils.mail_sms import send_email, send_sms


def create_interview(
    db: Session, student_id: int, interview_request: interview_schemas.InterviewInput
):

    # Ensure student exists
    student = db.query(StudentModel).filter_by(id=student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student session not found")

    # Retrieve session settings
    setting = db.query(SettingModel).first()
    if not setting:
        raise HTTPException(status_code=404, detail="Session settings not found")

    # Check if there is an existing interview at the same time
    conflict = (
        db.query(InterviewModel)
        .filter(InterviewModel.scheduled_time == interview_request.scheduled_time)
        .first()
    )
    if conflict:
        raise HTTPException(
            status_code=400,
            detail="Another interview is already scheduled at this time.",
        )

    # Check if the student already has an interview
    existing = (
        db.query(InterviewModel)
        .filter(InterviewModel.student_id == student_id)
        .filter(InterviewModel.session_id == setting.session_id)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=400, detail="This student already has an interview scheduled."
        )

    # Create and save interview record
    db_interview = InterviewModel(
        student_id=student_id,
        scheduled_time=interview_request.scheduled_time,
        status=InterviewStatus.pending,
        session_id=setting.session_id,
    )
    db.add(db_interview)
    db.commit()
    db.refresh(db_interview)

    return db_interview


def get_interview_by_student(db: Session, student_id: Optional[int] = None):
    """
    Retrieve a Interview of student from the database

    Parameters:
    - db (Session): The database session to execute queries.
    - student_id (int): The student's id

    Returns:
    - InterviewModel: Interview of student.
    """

    # Retrieve session settings
    setting = db.query(SettingModel).first()
    if not setting:
        raise HTTPException(status_code=404, detail="Session settings not found")

    query = db.query(InterviewModel).filter(
        InterviewModel.session_id == setting.session_id
    )

    if student_id is not None:
        query = query.filter(InterviewModel.student_id == student_id)

    # List of interviews
    interview = query.first()

    return interview


def get_interviews(
    db: Session, skip: int, limit: int, student_id: Optional[int] = None
):
    """
    Retrieves a list of interviews from the database

    Parameters:
    - db (Session): The database session to execute queries.
    - skip (int): The number of records to skip (used for pagination).
    - limit (int): The maximum number of records to retrieve (used for pagination).

    Returns:
    - List of InterviewModel: A list of interviews.
    """

    # Retrieve session settings
    setting = db.query(SettingModel).first()
    if not setting:
        raise HTTPException(status_code=404, detail="Session settings not found")

    query = db.query(InterviewModel).filter(
        InterviewModel.session_id == setting.session_id
    )

    if student_id is not None:
        query = query.filter(InterviewModel.student_id == student_id)

    # Apply pagination if skip and limit values are provided
    if skip is not None:
        query = query.offset(skip)
    if limit is not None:
        query = query.limit(limit)

    # List of interviews
    interviews = query.all()

    return interviews


def get_interview(db: Session, interview_id: int):
    """
    Retrieves a interview record by its ID from the database.

    Args:
        db (Session): The database session for executing queries.
        interview_id (int): The ID of the interview to retrieve.

    Returns:
        InterviewModel: The interview record if found.

    Raises:
        HTTPException: Raised with status 404 if interview is not found, or 400 in case of other errors.
    """
    # Query the database for a interview record by its ID
    interview = (
        db.query(InterviewModel).filter(InterviewModel.id == interview_id).first()
    )

    # If no interview is found, raise a 404 error
    if interview is None:
        raise HTTPException(status_code=404, detail="Interview not found")

    return interview


def update_interview(
    db: Session,
    interview_id: int,
    interview_request: interview_schemas.InterviewInput,
    current_user: user_schemas.User,
):
    """
    Update the scheduled time and status of an interview.

    Args:
        db (Session): Database session dependency.
        interview_id (int): ID of the interview to update.
        interview_request (InterviewInput): Object containing the scheduled time and status (Optional).
    Returns:
        Interview: The updated interview object.
    """
    interview = (
        db.query(InterviewModel).filter(InterviewModel.id == interview_id).first()
    )

    interview.scheduled_time = interview_request.scheduled_time
    interview.status = interview_request.status
    interview.scheduled_by_id = current_user.id
    db.commit()
    db.refresh(interview)

    # Fetch the Student Filiere record
    student_filiere = (
        db.query(StudentFiliereModel)
        .filter(StudentFiliereModel.student_id == interview.student_id)
        .filter(StudentFiliereModel.etat == Etat.final_choice)
        .first()
    )
    if student_filiere:
        student_filiere.etat = Etat.interview_scheduled
        db.commit()
        db.refresh(student_filiere)

    # Send a notification to the student
    notification_title = "Interview scheduling"
    notification_message = (
        f"Your interview is scheduled on “{interview.scheduled_time}”"
    )

    # Query the student based on the student ID
    student = (
        db.query(StudentModel).filter(StudentModel.id == interview.student_id).first()
    )

    notification_setting = (
        db.query(NotificationSettingModel)
        .filter(NotificationSettingModel.name == "Interview scheduling")
        .first()
    )

    if notification_setting:
        if notification_setting.default_enable_push:
            # Create in-app notification
            notification = NotificationModel(
                title=notification_title,
                message=notification_message,
                sent_at=func.now(),
            )
            db.add(notification)  # Add the notification to the database session
            db.commit()  # Commit the transaction to save the notification
            db.refresh(
                notification
            )  # Refresh the notification instance to update it with the generated ID

            # Create a student notification linking the student and notification
            student_notification = StudentNotificationModel(
                student_id=student.id, notification_id=notification.id
            )
            db.add(student_notification)  # Add the student notification to the session
            db.commit()
        if notification_setting.default_enable_email:
            # send mail to student for send notification
            send_email(student.email, notification_title, notification_message)

        if notification_setting.default_enable_sms:
            # send sms to student for send notification
            send_sms(student.phone, notification_message)

    return interview


def mark_as_completed(db: Session, interview_id: int):
    """
    Mark an interview as completed.

    Args:
        db (Session): Database session dependency.
        interview_id (int): ID of the interview to update.

    Returns:
        Interview: The updated interview object.
    """
    interview = (
        db.query(InterviewModel).filter(InterviewModel.id == interview_id).first()
    )
    if not interview:
        return None

    interview.status = InterviewStatus.completed
    db.commit()
    db.refresh(interview)

    # Fetch the Student Filiere record
    student_filiere = (
        db.query(StudentFiliereModel)
        .filter(StudentFiliereModel.student_id == interview.student_id)
        .filter(StudentFiliereModel.etat == Etat.interview_scheduled)
        .first()
    )
    if student_filiere:
        student_filiere.etat = Etat.interview_completed
        db.commit()
        db.refresh(student_filiere)
    return interview


def delete_interview(db: Session, interview_id: int):
    """
    Delete an interview by ID.

    Args:
        db (Session): Database session dependency.
        interview_id (int): ID of the interview to delete.

    Raises:
        HTTPException: If the interview does not exist.
    """
    interview = (
        db.query(InterviewModel).filter(InterviewModel.id == interview_id).first()
    )
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    db.delete(interview)
    db.commit()

from sqlalchemy.orm import Session, aliased
from sqlalchemy import and_
from app.models.v1.permissions_category import PermissionsCategoryEnum
from app.models.v1.student import Student as StudentModel
from app.models.v1.template_letter import TemplateLetterType
from app.schemas.v1 import student as student_schemas
from app.schemas.v1 import user as user_schemas
from fastapi import BackgroundTasks, HTTPException, File, UploadFile
from fastapi.responses import FileResponse
from app.models.v1.nationality import Nationality as NationalityModel
from app.models.v1.country import Country as CountryModel
from app.models.v1.city import City as CityModel
from app.models.v1.student_document_provided import (
    StudentDocumentProvided as StudentDocumentProvidedModel,
)
from app.models.v1.student_education_level import (
    StudentEducationLevel as StudentEducationLevelModel,
)
from app.models.v1.student_filiere import StudentFiliere as StudentFiliereModel
from app.models.v1.filiere_school_site_session import (
    FiliereSchoolSiteSession as FiliereSchoolSiteSessionModel,
)
from app.models.v1.student_session import StudentSession as StudentSessionModel
from app.models.v1.setting import Setting as SettingModel
from app.models.v1.notification_setting import (
    NotificationSetting as NotificationSettingModel,
)
from app.models.v1.student_notification import (
    StudentNotification as StudentNotificationModel,
)
from app.models.v1.interview import Interview as InterviewModel
from app.models.v1.rating import Rating as RatingModel
from app.models.v1.payment import Payment as PaymentModel
from app.models.v1.school_site import SchoolSite as SchoolSiteModel
from app.utils.enums.template_enum import TemplateEnum
from app.utils.security import *
from app.utils.config import settings
from app.utils.mail_sms import send_email
from app.utils.mail_sms import send_sms
from app.utils.helpers import student_email_exists
import os
import uuid
import shutil
import traceback
from app.utils.helpers import user_has_role
from app.utils.template_letter import TemplateLetterUtil
import mimetypes


def create_student(db: Session, student: student_schemas.StudentCreate):
    """
    Creates a new student in the system, assigns them to the current session,
    generates a password, and sends login credentials via email.

    Args:
        db (Session): The database session for querying and modifying the database.
        student (student_schemas.StudentCreate): The input schema containing student details for creating the student record.
        background_tasks (BackgroundTasks): FastAPI background tasks for performing asynchronous tasks (e.g., sending email).

    Returns:
        StudentModel: The created Student record, including the student session association.

    Raises:
        HTTPException:
            - 400: If the student email already exists in the system.
            - 404: If no session setting is found.
            - 400: If an error occurs during the student creation process, with the error details provided.
    """
    try:
        # Check if the student's email already exists
        if student_email_exists(db, student.email):
            raise HTTPException(status_code=400, detail="Student email already exists.")

        # Fetch the session settings, ensuring a valid session exists
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        if not student.password:
            raise HTTPException(
                status_code=404, detail=f"password : {student.password}"
            )

        # The password is now expected to be hashed at the endpoint level
        hashed_password = student.password

        # Generate a random integer between 100000 and 999999
        otp_code = random.randint(100000, 999999)

        # Create the Student record in the database
        db_student = StudentModel(
            first_name=student.first_name,
            last_name=student.last_name,
            email=student.email,
            phone=student.phone,
            gender=student.gender,
            password=hashed_password,
            verify_code=otp_code,
            country_id=student.country_id,
        )
        db.add(db_student)
        db.commit()
        db.refresh(db_student)

        # Create the associated Student Session record based on the current session setting
        db_student_session = StudentSessionModel(
            student_id=db_student.id, session_id=setting.session_id
        )
        db.add(db_student_session)
        db.commit()

        notification_setting = (
            db.query(NotificationSettingModel)
            .filter(NotificationSettingModel.name == "Student Verification")
            .first()
        )

        # Prepare email content with the generated login credentials
        subject = "Student Verification"
        body = (
            f"Hello {student.first_name} {student.last_name},\n\n"
            f"Congratulations! Your Account has been created successfully.\n"
            f"Please copy and past and Active your Account.\n"
            f"Your OTP code is {otp_code}\n"
        )
        confirmation_method = None
        if notification_setting:
            replacements = {
                "first_name": student.first_name,
                "last_name": student.last_name,
                "email": student.email,
                "phone": student.phone,
                "gender": student.gender
            }
            if notification_setting.default_enable_email:
                confirmation_token = create_access_token(
                    data={"sub": student.email, "email": student.email, "sub": str(db_student.id), "type": "student"},
                    expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
                )
                reset_link = (
                    f"{settings.FRONTEnd_URL}/auth/confirm?token={confirmation_token}"
                )
                replacements["link"] = reset_link
                (subject, body) = TemplateLetterUtil.get_letter(db, TemplateEnum.CONFIRMATION_REGISTRATION_STUDENT, TemplateLetterType.EMAIL, replacements)
                print(body)
                send_email(student.email, subject, body, content_type='html')
                confirmation_method = "email"
            elif notification_setting.default_enable_sms:
                (subject, body) = TemplateLetterUtil.get_letter(db, TemplateEnum.CONFIRMATION_REGISTRATION_STUDENT, TemplateLetterType.SMS, replacements)
                send_sms(student.phone, body)
                confirmation_method = "sms"

        return {"confirmation_method": confirmation_method, "student": db_student}
    
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error and raise an HTTPException
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_students(db: Session, skip: int, limit: int):
    """
    Retrieves a list of students associated with the current session, with optional pagination.

    Args:
        db (Session): The database session for querying.
        skip (int, optional): The number of records to skip for pagination. Defaults to 0.
        limit (int, optional): The maximum number of records to return. Defaults to 10.

    Returns:
        List[StudentModel]: A list of students for the current session.

    Raises:
        HTTPException:
            - 404: If no session setting is found.
            - 400: If an error occurs during the query.
    """
    try:
        # Get the session settings to filter students by the current session
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Query students for the current session with pagination

        query = db.query(StudentModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        students = (
            query.join(StudentSessionModel)
            .filter(StudentSessionModel.session_id == setting.session_id)
            .all()
        )

        return students
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_student(db: Session, student_id: int):
    """
    Retrieves a single student by their ID, ensuring they are part of the current session.

    Args:
        db (Session): The database session for querying.
        student_id (int): The ID of the student to retrieve.

    Returns:
        StudentModel: The student record if found.

    Raises:
        HTTPException:
            - 404: If no session setting is found or if the student does not exist.
            - 400: If an error occurs during the query.
    """
    try:
        # Get the session settings
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Query the student for the current session
        db_student = (
            db.query(StudentModel)
            .join(StudentSessionModel)
            .filter(StudentSessionModel.session_id == setting.session_id)
            .filter(StudentModel.id == student_id)
            .first()
        )

        if db_student is None:
            raise HTTPException(status_code=404, detail="Student not found")

        return db_student
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_student_by_email(db: Session, email: str):
    """
    Retrieve a student record by their email address.

    Args:
        db (Session): The database session.
        email (str): The email address of the student.

    Returns:
        StudentModel or None: The student record if found, otherwise None.
    """
    return db.query(StudentModel).filter(StudentModel.email == email).first()


def student_verification(db: Session, code: str):
    """
    Verify a student using a verification code.

    Args:
        db (Session): The database session.
        code (str): The verification code provided by the student.

    Raises:
        HTTPException: If the code is invalid or another error occurs.

    Returns:
        None
    """
    try:
        # Retrieve the student with the provided verification code
        student = (
            db.query(StudentModel).filter(StudentModel.verify_code == code).first()
        )
        if student is None:
            raise HTTPException(status_code=404, detail="Invalid Code")

        # Update the student's verification status
        student.verify_code = None
        student.is_active = True
        student.email_verified = True
        db.commit()
        db.refresh(student)
        return student
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def resend_register_code(db: Session, student: student_schemas.StudentBase):
    try:
        student = (
            db.query(StudentModel).filter(StudentModel.email == student.email).first()
        )
        if not student:
            raise HTTPException(status_code=404, detail="Student Email does not exist")

        if student.email_verified:
            raise HTTPException(status_code=404, detail="Already verfied your account")

        notification_setting = (
            db.query(NotificationSettingModel)
            .filter(NotificationSettingModel.name == "Student Verification")
            .first()
        )

        # Prepare email content with the generated login credentials
        subject = "Student Verification"
        body = (
            f"Hello {student.first_name} {student.last_name},\n\n"
            f"Congratulations! Your Account has been created successfully.\n"
            f"Please copy and past and Active your Account.\n"
            f"Your OTP code is {student.verify_code}\n"
        )
        if notification_setting:
            if notification_setting.default_enable_email:
                # send mail to notifie
                send_email(student.email, subject, body)

            if notification_setting.default_enable_sms:
                #
                send_sms(student.phone, body)

        return student
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_active_students(
    db: Session,
    skip: int,
    limit: int,
    current_user: user_schemas.User,
):
    """
    Retrieves a list of active students for the current session, with optional pagination.

    Args:
        db (Session): The database session for querying.
        skip (int, optional): The number of records to skip for pagination. Defaults to 0.
        limit (int, optional): The maximum number of records to return. Defaults to 10.

    Returns:
        List[StudentModel]: A list of active students for the current session.

    Raises:
        HTTPException:
            - 404: If no session setting is found.
            - 400: If an error occurs during the query.
    """
    try:
        # Get the session settings to filter active students by the current session
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Query active students for the current session with pagination

        query = db.query(StudentModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
            query = (
                query.join(
                    StudentFiliereModel,
                    StudentFiliereModel.student_id == StudentModel.id,
                )
                .join(
                    (FiliereSchoolSiteSessionModel),
                    StudentFiliereModel.filiere_school_site_session_id
                    == (FiliereSchoolSiteSessionModel).id,
                )
                .join(
                    (SchoolSiteModel),
                    (FiliereSchoolSiteSessionModel).school_site_id
                    == (SchoolSiteModel).id,
                )
                .filter((SchoolSiteModel).school_id == current_user.school_id)
            )

        return (
            query.join(StudentSessionModel)
            .filter(StudentSessionModel.session_id == setting.session_id)
            .filter(StudentModel.is_active == True)
            .all()
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_disable_students(db: Session, skip: int, limit: int):
    """
    Retrieves a list of disabled (inactive) students for the current session, with optional pagination.

    Args:
        db (Session): The database session for querying.
        skip (int, optional): The number of records to skip for pagination. Defaults to 0.
        limit (int, optional): The maximum number of records to return. Defaults to 10.

    Returns:
        List[StudentModel]: A list of disabled (inactive) students for the current session.

    Raises:
        HTTPException:
            - 404: If no session setting is found.
            - 400: If an error occurs during the query.
    """
    try:
        # Get the session settings to filter disabled students by the current session
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Query disabled students for the current session with pagination

        query = db.query(StudentModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        return (
            query.join(StudentSessionModel)
            .filter(StudentSessionModel.session_id == setting.session_id)
            .filter(StudentModel.is_active == False)
            .all()
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def search_students(
    db: Session,
    search_student: student_schemas.SearchStudentsInput,
    skip: int,
    limit: int,
    current_user: user_schemas.User,
):
    """
    Searches for students based on various fields (e.g., first name, last name, email, etc.)
    and supports pagination. The search is filtered based on the current session and can be narrowed
    down further by gender, country, nationality, city, and who created the record.

    Args:
        db (Session): The database session for querying.
        search_student (student_schemas.SearchStudentsInput): The search criteria input.
        skip (int, optional): The number of records to skip for pagination. Defaults to 0.
        limit (int, optional): The maximum number of records to return. Defaults to 10.

    Returns:
        List[StudentModel]: A list of students matching the search criteria.

    Raises:
        HTTPException:
            - 404: If no session setting is found.
            - 400: If an error occurs during the query.
    """
    try:
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        query = (
            db.query(StudentModel)
            .outerjoin(NationalityModel)
            .outerjoin(CityModel)
            .filter(
                (StudentModel.first_name.ilike(f"%{search_student.search}%"))
                | (StudentModel.last_name.ilike(f"%{search_student.search}%"))
                | (StudentModel.email.ilike(f"%{search_student.search}%"))
                | (StudentModel.phone.ilike(f"%{search_student.search}%"))
                | (StudentModel.birth_place.ilike(f"%{search_student.search}%"))
                | (StudentModel.identity_number.ilike(f"%{search_student.search}%"))
                | (StudentModel.postal_code.ilike(f"%{search_student.search}%"))
                | (StudentModel.address.ilike(f"%{search_student.search}%"))
                | (NationalityModel.name.ilike(f"%{search_student.search}%"))
                | (CityModel.name.ilike(f"%{search_student.search}%"))
            )
            .join(StudentSessionModel)
            .filter(
                StudentSessionModel.session_id == setting.session_id,
                # StudentModel.is_active == True
            )
        )

        if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
            query = (
                query.join(
                    StudentFiliereModel,
                    StudentFiliereModel.student_id == StudentModel.id,
                )
                .join(
                    (FiliereSchoolSiteSessionModel),
                    StudentFiliereModel.filiere_school_site_session_id
                    == (FiliereSchoolSiteSessionModel).id,
                )
                .join(
                    (SchoolSiteModel),
                    (FiliereSchoolSiteSessionModel).school_site_id
                    == (SchoolSiteModel).id,
                )
                .filter((SchoolSiteModel).school_id == current_user.school_id)
            )
            # .join(StudentFiliereModel,
            #         StudentFiliereModel.filiere_school_site_session.school.userid==SchoolModel.id,
            #     )

        if search_student.gender:
            query = query.filter(StudentModel.gender == search_student.gender)

        if search_student.country_id:
            query = query.filter(
                NationalityModel.country_id == search_student.country_id
            )

        if search_student.nationality_id:
            query = query.filter(
                StudentModel.nationality_id == search_student.nationality_id
            )

        if search_student.city_id:
            query = query.filter(StudentModel.city_id == search_student.city_id)

        if search_student.created_by_id:
            query = query.filter(
                StudentModel.created_by_id == search_student.created_by_id
            )

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        students = query.all()
        return students
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def update_student(db: Session, student_id: int, student: student_schemas.StudentInput):
    """
    Updates an existing student's information. It verifies that the student exists and checks
    for email uniqueness. It also validates the nationality and city based on the provided IDs.

    Args:
        db (Session): The database session for querying.
        student_id (int): The ID of the student to be updated.
        student (student_schemas.StudentInput): The new student data.

    Returns:
        StudentModel: The updated student record.

    Raises:
        HTTPException:
            - 404: If the student is not found or if nationality/city is invalid.
            - 400: If the student email already exists.
    """
    try:
        if not db.query(StudentModel).filter(StudentModel.id == student_id).first():
            raise HTTPException(status_code=404, detail="Student not found")

        if student_email_exists(db, student.email, exclude_id=student_id):
            raise HTTPException(status_code=400, detail="Student email already exists.")

        nationality = (
            db.query(NationalityModel)
            .filter(NationalityModel.id == student.nationality_id)
            .first()
        )
        city = (
            db.query(CityModel)
            .filter(CityModel.id == student.city_id)
            .filter(CityModel.country_id == nationality.country_id)
            .first()
        )

        if not nationality:
            raise HTTPException(status_code=404, detail="No valid nationality found")
        if not city:
            raise HTTPException(status_code=404, detail="No valid City found")

        db_student = (
            db.query(StudentModel).filter(StudentModel.id == student_id).first()
        )
        db_student.first_name = student.first_name
        db_student.last_name = student.last_name
        db_student.email = student.email
        db_student.phone = student.phone
        db_student.gender = student.gender
        db_student.date_of_birth = student.date_of_birth
        db_student.birth_place = student.birth_place
        db_student.identity_number = student.identity_number
        db_student.expiry_date = student.expiry_date
        db_student.postal_code = student.postal_code
        db_student.address = student.address
        db_student.nationality_id = student.nationality_id
        db_student.city_id = student.city_id
        db_student.country_id = student.country_id if student.country_id else None

        db.commit()
        db.refresh(db_student)
        return db_student
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def delete_student(db: Session, student_id: int):
    """
    Deletes a student from the database. It first checks if the student exists and then checks
    if the student is referenced in any related records (like sessions or documents) before deletion.

    Args:
        db (Session): The database session for querying.
        student_id (int): The ID of the student to be deleted.

    Returns:
        bool: True if the student was successfully deleted.

    Raises:
        HTTPException:
            - 404: If the student is not found.
            - 400: If the student is referenced in other records and cannot be deleted.
    """
    try:
        if not db.query(StudentModel).filter_by(id=student_id).first():
            raise HTTPException(status_code=404, detail="Student not found")

        # student_sessions = db.query(StudentSessionModel.id).filter(StudentSessionModel.student_id == student_id).all()
        # ids = [student_session[0] for student_session in student_sessions]

        # Check if the student is referenced in any other table
        is_referenced = (
            db.query(StudentDocumentProvidedModel)
            .filter(StudentDocumentProvidedModel.student_id == student_id)
            .first()
            or db.query(StudentEducationLevelModel)
            .filter(StudentEducationLevelModel.student_id == student_id)
            .first()
            or db.query(InterviewModel)
            .filter(InterviewModel.student_id == student_id)
            .first()
            or db.query(RatingModel)
            .filter(RatingModel.student_id == student_id)
            .first()
            or db.query(PaymentModel)
            .filter(PaymentModel.student_id == student_id)
            .first()
            or db.query(StudentNotificationModel)
            .filter(StudentNotificationModel.student_id == student_id)
            .first()
            or db.query(StudentFiliereModel)
            .filter(StudentFiliereModel.student_id == student_id)
            .first()
        )

        if is_referenced:
            raise HTTPException(
                status_code=400,
                detail="Student is referenced in other records and cannot be deleted",
            )

        db.query(StudentSessionModel).filter(
            StudentSessionModel.student_id == student_id
        ).delete()
        student = db.query(StudentModel).filter_by(id=student_id).first()
        db.delete(student)
        db.commit()
        return True
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def activate_student(db: Session, student_id: int):
    """
    Activates a previously inactive student.

    Args:
        db (Session): The database session for querying.
        student_id (int): The ID of the student to activate.

    Returns:
        StudentModel: The activated student record.

    Raises:
        HTTPException:
            - 404: If the student is not found.
    """
    try:
        if not db.query(StudentModel).filter(StudentModel.id == student_id).first():
            raise HTTPException(status_code=404, detail="Student not found")
        db_student = (
            db.query(StudentModel).filter(StudentModel.id == student_id).first()
        )
        db_student.is_active = True
        db.commit()
        db.refresh(db_student)
        return db_student
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def disactivate_student(db: Session, student_id: int):
    """
    Disactivates an active student.

    Args:
        db (Session): The database session for querying.
        student_id (int): The ID of the student to disactivate.

    Returns:
        StudentModel: The disactivated student record.

    Raises:
        HTTPException:
            - 404: If the student is not found.
    """
    try:
        if not db.query(StudentModel).filter(StudentModel.id == student_id).first():
            raise HTTPException(status_code=404, detail="Student not found")
        db_student = (
            db.query(StudentModel).filter(StudentModel.id == student_id).first()
        )
        db_student.is_active = False
        db.commit()
        db.refresh(db_student)
        return db_student
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def change_student_password(
    db: Session, student_id: int, student: student_schemas.StudentPasswordInput
):
    """
    Changes a student's password after verifying the old password.

    Args:
        db (Session): The database session for querying.
        student_id (int): The ID of the student whose password will be changed.
        student (student_schemas.StudentPasswordInput): The new password information.

    Returns:
        StudentModel: The student record with the updated password.

    Raises:
        HTTPException:
            - 404: If the student is not found or if the old password is incorrect.
    """
    try:
        if not db.query(StudentModel).filter(StudentModel.id == student_id).first():
            raise HTTPException(status_code=404, detail="Student not found")

        db_student = (
            db.query(StudentModel).filter(StudentModel.id == student_id).first()
        )

        # Verifying the password
        is_correct = verify_password(student.old_password, db_student.password)
        if not is_correct:
            raise HTTPException(status_code=404, detail="Password is incorrect")

        student_schemas.StudentPasswordInput.validate(student)

        hashed_password = get_password_hash(student.new_password)
        db_student.password = hashed_password
        db.commit()
        db.refresh(db_student)
        return db_student
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def upload_profile(db: Session, student_id: int, file: UploadFile = File(...)):
    """
    Uploads a profile image for a student. The image is saved to a specified directory with a unique filename.

    Args:
        db (Session): The database session for querying.
        student_id (int): The ID of the student for whom the profile image is being uploaded.
        file (UploadFile): The uploaded file object.

    Returns:
        StudentModel: The student record with the updated image path.

    Raises:
        HTTPException:
            - 404: If the student is not found.
    """
    try:
        student = db.query(StudentModel).filter(StudentModel.id == student_id).first()

        if not student:
            raise HTTPException(status_code=404, detail="No valid Student found")

        # Step 1: Create the upload directory if it doesn't exist
        if not os.path.exists(settings.UPLOAD_DIRECTORY):
            os.makedirs(settings.UPLOAD_DIRECTORY)

        # Step 2: Save the uploaded file to disk
        if file:
            # Step 2: Generate a unique filename using UUID
            file_extension = file.filename.split(".")[-1]  # Get file extension
            unique_filename = (
                f"{uuid.uuid4()}.{file_extension}"  # Create unique filename
            )

            file_location = f"{settings.UPLOAD_DIRECTORY}/{unique_filename}"  # Full path with unique name

            # Step 3: Save the file to disk
            with open(file_location, "wb+") as file_object:
                shutil.copyfileobj(file.file, file_object)

            if student:
                student.image = unique_filename

        db.commit()
        db.refresh(student)

        return student
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_profile_picture(db: Session, file_name: str):
    file_path = os.path.join(settings.UPLOAD_DIRECTORY, file_name)

    # Check if file exists
    if not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="Profile picture not found")

    # Return the profile picture as a file response
    return FileResponse(file_path, media_type="image/jpeg", filename=file_name)


def upload_payment_receipt(
    db: Session, student_id: int, payment_receipt: UploadFile = File(...)
):

    try:

        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        student = db.query(StudentModel).filter(StudentModel.id == student_id).first()

        if not student:
            raise HTTPException(status_code=404, detail="No valid Student found")

        db_student_session = (
            db.query(StudentSessionModel)
            .filter(StudentSessionModel.student_id == student_id)
            .filter(StudentSessionModel.session_id == setting.session_id)
            .first()
        )
        

        # Step 1: Create the upload directory if it doesn't exist
        if not os.path.exists(settings.UPLOAD_DIRECTORY):
            os.makedirs(settings.UPLOAD_DIRECTORY)

        # Step 2: Save the uploaded file to disk
        if payment_receipt:
            # Step 2: Generate a unique filename using UUID
            file_extension = payment_receipt.filename.split(".")[
                -1
            ]  # Get file extension
            unique_filename = (
                f"{uuid.uuid4()}.{file_extension}"  # Create unique filename
            )

            file_location = f"{settings.UPLOAD_DIRECTORY}/{unique_filename}"  # Full path with unique name

            # Step 3: Save the file to disk
            with open(file_location, "wb+") as file_object:
                shutil.copyfileobj(payment_receipt.file, file_object)
                
                
            if db_student_session:
                db_student_session.payment_receipt= unique_filename
                db.commit()

        db.commit()
        db.refresh(student)

        return student
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))



def get_payment_receipt(db: Session, file_name: str):
    file_path = os.path.join(settings.UPLOAD_DIRECTORY, file_name)

    # Check if file exists
    if not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="Receipt not found")

    # Return the profile picture as a file response
    return FileResponse(file_path, media_type="image/jpeg", filename=file_name)


def search_registered_students(
    db: Session,
    search_student: student_schemas.SearchStudentsInput,
    skip: int,
    limit: int,
    current_user: user_schemas.User,
):
    
    try:
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        query = (
            db.query(StudentModel)
            .outerjoin(NationalityModel)
            .outerjoin(CityModel)
            .outerjoin(CountryModel)
            .filter(
                (StudentModel.first_name.ilike(f"%{search_student.search}%"))
                | (StudentModel.last_name.ilike(f"%{search_student.search}%"))
                | (StudentModel.email.ilike(f"%{search_student.search}%"))
                | (StudentModel.phone.ilike(f"%{search_student.search}%"))
                | (StudentModel.birth_place.ilike(f"%{search_student.search}%"))
                | (StudentModel.identity_number.ilike(f"%{search_student.search}%"))
                | (StudentModel.postal_code.ilike(f"%{search_student.search}%"))
                | (StudentModel.address.ilike(f"%{search_student.search}%"))
                | (NationalityModel.name.ilike(f"%{search_student.search}%"))
                | (CountryModel.name.ilike(f"%{search_student.search}%"))
                | (CityModel.name.ilike(f"%{search_student.search}%"))
            )
            .join(StudentSessionModel)
            .filter(
                StudentSessionModel.session_id == setting.session_id,
                # StudentModel.is_active == True
            )
        )

        if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
            query = (
                query
                .join(
                    (SchoolSiteModel),
                    (StudentSessionModel).school_site_id
                    == (SchoolSiteModel).id,
                )
                .filter((SchoolSiteModel).school_id == current_user.school_id)
            )
           

        if search_student.gender:
            query = query.filter(StudentModel.gender == search_student.gender)

        if search_student.country_id:
            query = query.filter(
                NationalityModel.country_id == search_student.country_id
            )

        if search_student.nationality_id:
            query = query.filter(
                StudentModel.nationality_id == search_student.nationality_id
            )

        if search_student.city_id:
            query = query.filter(StudentModel.city_id == search_student.city_id)

        if search_student.created_by_id:
            query = query.filter(
                StudentModel.created_by_id == search_student.created_by_id
            )
            
        if search_student.school_site_id:
            query = query.filter(StudentSessionModel.school_site_id == search_student.school_site_id)

        if search_student.filiere_id:
            query = query.filter(StudentSessionModel.filiere_id == search_student.filiere_id)
            
        query = query.filter(
            StudentSessionModel.school_site_id != None,
                StudentSessionModel.filiere_id != None
            )

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        students = query.all()
        return students
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
    
def download_student_payment_receipt(db: Session, student_session_id: int):


    try:
        db_student_session = (
            db.query(StudentSessionModel)
            .filter(StudentSessionModel.id == student_session_id)
            .first()
        )

        if db_student_session is None:
            raise HTTPException(
                status_code=404, detail="Student Session not found"
            )

        # Check if the file exists
        if not os.path.exists(f"{settings.UPLOAD_DIRECTORY}/{db_student_session.payment_receipt}"):
            raise HTTPException(status_code=404, detail="File not found")
        
        mime_type, _ = mimetypes.guess_type(db_student_session.payment_receipt)
        if mime_type is None:
            mime_type = "application/octet-stream"

        # Include Content-Disposition header for download
        disposition = (
            "inline"
            if db_student_session.payment_receipt.lower().endswith(".pdf")
            else "attachment"
        )
        headers = {
            "Content-Disposition": f'{disposition}; filename="{db_student_session.payment_receipt}"'
        }

        # Return the file as a response for download
        return FileResponse(
           f"{settings.UPLOAD_DIRECTORY}/{db_student_session.payment_receipt}",
            media_type=mime_type,
            filename=db_student_session.payment_receipt,
            headers=headers,
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback in case of an error
        raise HTTPException(status_code=400, detail=str(e))
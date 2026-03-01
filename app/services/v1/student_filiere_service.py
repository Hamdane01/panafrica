from sqlalchemy.orm import Session
from sqlalchemy import asc, desc, or_, and_, cast, String, exists
from fastapi import HTTPException
from app.models.v1.student_filiere import StudentFiliere as StudentFiliereModel
from app.models.v1.student_session import StudentSession as StudentSessionModel
from app.models.v1.filiere_school_site_session import (
    FiliereSchoolSiteSession as FiliereSchoolSiteSessionModel,
)
from app.models.v1.filiere import Filiere as FiliereModel
from app.schemas.v1 import student_filiere as student_filiere_schemas
from app.schemas.v1 import user as user_schemas
from app.schemas.v1 import student as student_schemas
from app.models.v1.setting import Setting as SettingModel
from app.models.v1.school_site import SchoolSite as SchoolSiteModel
from app.models.v1.student_filiere import ApplicationStatus, Etat, Status
from app.models.v1.student import Student as StudentModel
from app.models.v1.nationality import Nationality as NationalityModel
from app.models.v1.city import City as CityModel
from app.models.v1.country import Country as CountryModel
from app.models.v1.training_level import TrainingLevel as TrainingLevelModel
from app.models.v1.user import User as UserModel
from app.models.v1.domain import Domain as DomainModel
from app.models.v1.student_education_level import (
    StudentEducationLevel as StudentEducationLevelModel,
)
from app.models.v1.student_document_provided import (
    StudentDocumentProvided as StudentDocumentProvidedModel,
)
from app.models.v1.document_to_provide import (
    DocumentToProvide as DocumentToProvideModel,
)
from app.models.v1.student_document_provided import DocumentType
from app.models.v1.access_condition import ConditionType
from app.models.v1.student_education_level import Mention
from app.models.v1.notification import Notification as NotificationModel
from app.models.v1.role import Role as RoleModel
from app.models.v1.user_notification import UserNotification as UserNotificationModel
from app.models.v1.student_notification import (
    StudentNotification as StudentNotificationModel,
)
from app.models.v1.certificate import Certificate as CertificateModel
from app.models.v1.payment import PaymentStatus, Payment as PaymentModel
from app.models.v1.fee import Category, ApplicableTo, Fee as FeeModel
from app.models.v1.student_certificate import (
    StudentCertificate as StudentCertificateModel,
)
from app.models.v1.notification_setting import (
    NotificationSetting as NotificationSettingModel,
)
from app.models.v1.user_role import *
from app.models.v1.permissions_category import PermissionsCategoryEnum
from app.services.v1.student_certificate_service import generate_certificate_number
from datetime import date
from app.utils.mail_sms import send_email, send_sms
from sqlalchemy.sql import func
from app.utils.helpers import user_has_role
from typing import Optional
from datetime import datetime,timedelta
import traceback
import logging

logger = logging.getLogger(__name__)

def request_student_filiere(
    db: Session,
    student_filiere: student_filiere_schemas.StudentFiliereInput,
    current_student: student_schemas.Student,
):
    try:

        # Step 1: Validate that session settings exist.
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Step 2: Validate that the student session exists.
        # student_session = db.query(StudentSessionModel).filter_by(student_id=current_student.id).filter_by(session_id=setting.session_id).first()
        # if not student_session:
        #     raise HTTPException(status_code=404, detail="No valid Student found")

        # Step 3: Validate that all provided filiere IDs are valid.
        filieres = (
            db.query(FiliereModel)
            .filter(FiliereModel.id.in_(student_filiere.filiere_ids))
            .all()
        )
        if not filieres or len(filieres) != len(student_filiere.filiere_ids):
            raise HTTPException(
                status_code=404, detail="One or more invalid Filiere found"
            )

        # Step 4: Validate the student's essential personal information.
        student = (
            db.query(StudentModel).filter(StudentModel.id == current_student.id).first()
        )
        if any(
            [
                not student.date_of_birth,
                not student.identity_number,
                not student.gender,
                not student.nationality_id,
                not student.city_id,
            ]
        ):
            raise HTTPException(
                status_code=400, detail="Please save all your information."
            )

        # Step 5: Validate that the student has records of their education levels.
        student_education_levels = (
            db.query(StudentEducationLevelModel)
            .filter_by(student_id=current_student.id)
            .all()
        )
        if not student_education_levels:
            raise HTTPException(
                status_code=404,
                detail="No records of previous education levels for this student",
            )

        # Step 6: Validate that the student has provided all required documents.
        required_documents_count = (
            db.query(DocumentToProvideModel).filter_by(is_required=True).count()
        )
        required_provided_documents_count = (
            db.query(StudentDocumentProvidedModel)
            .join(DocumentToProvideModel)
            .filter(
                StudentDocumentProvidedModel.student_id == current_student.id,
                StudentDocumentProvidedModel.document_type == DocumentType.online,
                DocumentToProvideModel.is_required == True,
            )
            .count()
        )
        
        

        if required_provided_documents_count < required_documents_count :
            raise HTTPException(
                status_code=400, detail="Please save all required documents"
            )
            
            
        required_provided_documents_valid_count = (
            db.query(StudentDocumentProvidedModel)
            .join(DocumentToProvideModel)
            .filter(
                StudentDocumentProvidedModel.student_id == current_student.id,
                StudentDocumentProvidedModel.document_type == DocumentType.online,                
                StudentDocumentProvidedModel.status == Status.valid,
                DocumentToProvideModel.is_required == True,
            )
            .count()
        )
        
        if required_provided_documents_valid_count < required_documents_count :
            raise HTTPException(
                status_code=400, detail="Your documents are not yet validated"
            )

        # Step 7: Process each selected filiere, performing access condition checks.
        student_filieres_count = (
            db.query(StudentFiliereModel)
            .filter_by(student_id=current_student.id).filter(
                and_(
                    StudentFiliereModel.status!=ApplicationStatus.canceled,
                    StudentFiliereModel.status!=ApplicationStatus.rejected,
                    StudentFiliereModel.status!=ApplicationStatus.rejected_registration,
                    StudentFiliereModel.status!=ApplicationStatus.invalidated
                )
                
                )
            .count()
        )

        if student_filieres_count >= setting.maximum_request_number:
            raise HTTPException(
                status_code=400,
                detail="You have exceeded the maximum number of registration requests.",
            )
            
        student_filiere_approved = (
                db.query(StudentFiliereModel)
                .filter_by(
                    student_id=current_student.id,
                    status=ApplicationStatus.enrolled,
                )
                .first()
            )
            
        if student_filiere_approved:
            raise HTTPException(
                status_code=400,
                detail="You cannot add a new registration request, your registration has already been approved.",
            )

        # Step 8: Process each selected filiere, performing access condition checks.
        for filiere_id in student_filiere.filiere_ids:
            filiere_school_site_session = (
                db.query(FiliereSchoolSiteSessionModel)
                .join(FiliereModel)
                .filter(
                    FiliereSchoolSiteSessionModel.session_id == setting.session_id,
                    FiliereSchoolSiteSessionModel.school_site_id
                    == student_filiere.school_site_id,
                    FiliereSchoolSiteSessionModel.filiere_id == filiere_id,
                )
                .first()
            )

            if not filiere_school_site_session:
                filiere = (
                    db.query(FiliereModel)
                    .filter(FiliereModel.id.in_(student_filiere.filiere_ids))
                    .first()
                )
                raise HTTPException(
                    status_code=404,
                    detail=f"Filiere  '{filiere.name}' not found for school site and current session",
                )

            current_date = datetime.utcnow()  # Get the current date and time (UTC)

            if (
                filiere_school_site_session.admission_deadline
                and filiere_school_site_session.admission_deadline < current_date
            ):
                raise HTTPException(
                    status_code=404,
                    detail="The deadline has passed.",
                )
                
            if (
                filiere_school_site_session.start_date 
                and filiere_school_site_session.start_date > current_date
            ):
                raise HTTPException(
                    status_code=404,
                    detail="Registrations have not yet opened.",
                )

            # Step 8.1: Check if the student meets the education level requirement for the filiere.
            required_education_level = (
                filiere_school_site_session.filiere.training_level.min_education_level_id
            )
            if required_education_level:
                student_education_level = (
                    db.query(StudentEducationLevelModel)
                    .filter(
                        StudentEducationLevelModel.student_id == current_student.id,
                        StudentEducationLevelModel.education_level_id
                        == required_education_level,
                    )
                    .first()
                )

                if not student_education_level:
                    raise HTTPException(
                        status_code=400,
                        detail=f"For registration in filiere '{filiere_school_site_session.filiere.name}', a diploma equivalent to '{filiere_school_site_session.filiere.training_level.min_education_level.name}' is required",
                    )

            # Step 8.2: Check specific access conditions for the filiere (education level, domain, mention, mark, graduation year, age).
            for access_condition in filiere_school_site_session.access_conditions:

                if access_condition.condition_type == ConditionType.education_level:
                    student_education_level = (
                        db.query(StudentEducationLevelModel)
                        .filter(
                            StudentEducationLevelModel.student_id == current_student.id,
                            StudentEducationLevelModel.education_level_id
                            == access_condition.min_education_level_id,
                        )
                        .first()
                    )

                    if not student_education_level:
                        raise HTTPException(
                            status_code=400,
                            detail=f"For registration in filiere '{filiere_school_site_session.filiere.name}', a diploma equivalent to '{access_condition.min_education_level.name}' is required",
                        )

                if access_condition.condition_type == ConditionType.domain:

                    # Extract domain IDs from the list of Domain objects
                    domain_ids = [domain.id for domain in access_condition.domains]

                    student_education_level = (
                        db.query(StudentEducationLevelModel)
                        .filter(
                            StudentEducationLevelModel.student_id == current_student.id,
                            StudentEducationLevelModel.education_level_id
                            == required_education_level,
                            StudentEducationLevelModel.domain_id.in_(domain_ids),
                        )
                        .first()
                    )

                    if not student_education_level:
                        raise HTTPException(
                            status_code=400,
                            detail=f"For registration in filiere '{filiere_school_site_session.filiere.name}', You must have a diploma in one of these fields: '{access_condition.domains}'",
                        )

                if access_condition.condition_type == ConditionType.mention:

                    # Define the order of mentions
                    mentions_order = [
                        Mention.passable,
                        Mention.Pretty_good,
                        Mention.good,
                        Mention.very_good,
                        Mention.excellent,
                    ]

                    ## Fetch the student's education level from the database
                    student_education_level = (
                        db.query(StudentEducationLevelModel)
                        .filter(
                            StudentEducationLevelModel.student_id == current_student.id,
                            StudentEducationLevelModel.education_level_id
                            == required_education_level,
                        )
                        .first()
                    )

                    # Validate if the student's mention meets the minimum required mention
                    if mentions_order.index(
                        student_education_level.mention
                    ) < mentions_order.index(access_condition.min_mention):
                        raise HTTPException(
                            status_code=400,
                            detail=(
                                f"For registration in filiere '{filiere_school_site_session.filiere.name}', "
                                f"You must have a degree with at least a '{access_condition.min_mention.value}' mention."
                            ),
                        )

                if access_condition.condition_type == ConditionType.mark:

                    ## Fetch the student's education level from the database
                    student_education_level = (
                        db.query(StudentEducationLevelModel)
                        .filter(
                            StudentEducationLevelModel.student_id == current_student.id,
                            StudentEducationLevelModel.education_level_id
                            == required_education_level,
                        )
                        .first()
                    )

                    student_mark = (
                        student_education_level.mark
                        / student_education_level.total_marks
                    ) * 20

                    if student_mark < access_condition.min_mark:
                        raise HTTPException(
                            status_code=400,
                            detail=(
                                f"For registration in filiere '{filiere_school_site_session.filiere.name}', "
                                f"You must have a degree with at least a grade of '{access_condition.min_mark}'"
                            ),
                        )

                if access_condition.condition_type == ConditionType.graduation_year:

                    student_education_level = (
                        db.query(StudentEducationLevelModel)
                        .filter(
                            StudentEducationLevelModel.student_id == current_student.id,
                            StudentEducationLevelModel.education_level_id
                            == required_education_level,
                        )
                        .first()
                    )

                    if (
                        student_education_level.graduation_year
                        < access_condition.min_graduation_year
                    ):
                        raise HTTPException(
                            status_code=400,
                            detail=(
                                f"For registration in filiere '{filiere_school_site_session.filiere.name}', "
                                f"You must have a diploma obtained after '{access_condition.min_graduation_year}'"
                            ),
                        )

                if access_condition.condition_type == ConditionType.age:
                    today = date.today()
                    age = (
                        today.year
                        - student.date_of_birth.year
                        - (
                            (today.month, today.day)
                            < (student.date_of_birth.month, student.date_of_birth.day)
                        )
                    )

                    if age > access_condition.max_age:
                        raise HTTPException(
                            status_code=400,
                            detail=(
                                f"For registration in filiere '{filiere_school_site_session.filiere.name}', "
                                f"You must be '{access_condition.max_age}' years old or younger"
                            ),
                        )

            # Step 9: Check or create/update the StudentFiliere record for the student.
            db_student_filiere = (
                db.query(StudentFiliereModel)
                .filter_by(
                    student_id=current_student.id,
                    filiere_school_site_session_id=filiere_school_site_session.id,
                )
                .first()
            )

            if db_student_filiere:
                db_student_filiere.filiere_school_site_session_id = (
                    filiere_school_site_session.id
                )
            else:
                db_student_filiere = StudentFiliereModel(
                    student_id=current_student.id,
                    filiere_school_site_session_id=filiere_school_site_session.id,
                )
                db.add(db_student_filiere)
                db.commit()
                db.refresh(db_student_filiere)

                notification_setting = (
                    db.query(NotificationSettingModel)
                    .filter(
                        NotificationSettingModel.name
                        == "Registration Application Created"
                    )
                    .first()
                )

                # Send a notification to the admin, and school site selected
                title = "Application for registration"
                message = f"Student '{db_student_filiere.student.first_name} {db_student_filiere.student.last_name}' asked to register for the '{db_student_filiere.filiere.training_level.name}' in the '{db_student_filiere.filiere.name}' filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site"
                notification_title ="student_registration_request_title"
                notification_message ="student_registration_request_message"
                notification_variables = {
                    "first_name": db_student_filiere.student.first_name,
                    "last_name": db_student_filiere.student.last_name,
                    "training_level": db_student_filiere.filiere.training_level.name,
                    "filiere_name": db_student_filiere.filiere.name,
                    "school_site": db_student_filiere.filiere_school_site_session.school_site.name
                }

                # Fetch the 'school' role from the database
                school_role = (
                    db.query(RoleModel).filter(RoleModel.category_permission_id == PermissionsCategoryEnum.SCHOOL_ADMIN).first()
                )

                # Retrieve the users who are either admins or the school user
                users = (
                    db.query(UserModel)
                    .join(user_roles)
                    .filter(
                        or_(
                            user_roles.c.role_id != school_role.id,
                            UserModel.school_id
                            == db_student_filiere.filiere_school_site_session.school_site.school_id,
                        )
                    )
                    .all()
                )

                if notification_setting:
                    if notification_setting.default_enable_push:
                        # Create in-app notification
                        notification = NotificationModel(
                            title=notification_title,
                            message=notification_message,
                            variables=notification_variables,
                            sent_at=func.now(),
                        )
                        db.add(
                            notification
                        )  # Add the notification to the database session
                        db.commit()  # Commit the transaction to save the notification
                        db.refresh(
                            notification
                        )  # Refresh the notification instance to update it with the generated ID

                        if users:
                            # Create user notifications
                            for user in users:
                                user_notification = UserNotificationModel(
                                    user_id=user.id, notification_id=notification.id
                                )
                                db.add(user_notification)

                                # Email logic
                                db.commit()

                    if notification_setting.default_enable_email:
                        # send mail to users for send notification
                        if users:
                            for user in users:
                                send_email(
                                    user.email, title, message
                                )

                    if notification_setting.default_enable_sms:
                        # send sms to users for send notification
                        if users:
                            for user in users:
                                send_sms(user.phone, message)

        # Step 9: Delete any filieres that were not included in the new list.
        # school_filieres_to_delete = db.query(StudentFiliereModel).join(FiliereSchoolSiteSessionModel).filter(
        #     FiliereSchoolSiteSessionModel.school_site_id == student_filiere.school_site_id,
        #     FiliereSchoolSiteSessionModel.session_id == setting.session_id,
        #     ~FiliereSchoolSiteSessionModel.filiere_id.in_(student_filiere.filiere_ids)
        # ).all()

        # for school_filiere_to_delete in school_filieres_to_delete:
        #     db.delete(school_filiere_to_delete)

        # Commit the changes to the database.
        db.commit()

        # Return the updated list of student filieres
        student_filieres = (
            db.query(StudentFiliereModel).filter_by(student_id=current_student.id).all()
        )
        return student_filieres
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()
        error_trace = traceback.format_exc()

        raise HTTPException(status_code=400, detail=str(error_trace))


def get_student_filieres(
    db: Session,
    student_id: int,
    skip: int,
    limit: int,
    current_user: user_schemas.User = None,
):
    try:

        query = db.query(StudentFiliereModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        student_filieres = query.filter(
            StudentFiliereModel.student_id == student_id
        ).all()

        return student_filieres
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


def get_all_student_filieres(
    db: Session,
    skip: int,
    limit: int,
    current_user: user_schemas.User = None,
    current_student: student_schemas.Student = None,
    search: Optional[str] = "",
):
    try:
        # Get session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")
        
       

        # Fetch all student filieres for the current session

        query = (
            db.query(StudentFiliereModel)
            .join(
                StudentModel, StudentFiliereModel.student_id == StudentModel.id
            )  # FK for student
            .join(
                NationalityModel, StudentModel.nationality_id == NationalityModel.id
            )  # FK for nationality
            .join(
                FiliereSchoolSiteSessionModel,
                StudentFiliereModel.filiere_school_site_session_id
                == FiliereSchoolSiteSessionModel.id,
            )  # FK for filiere_school_site_session
            .join(
                FiliereModel,
                FiliereSchoolSiteSessionModel.filiere_id == FiliereModel.id,
            )  # FK for filiere
            .join(
                TrainingLevelModel,
                FiliereModel.training_level_id == TrainingLevelModel.id,
            )  # FK for training level
            .join(
                DomainModel, FiliereModel.domain_id == DomainModel.id
            )  # FK for domain
            .join(
                CountryModel, NationalityModel.country_id == CountryModel.id
            )  # FK for nationality's country
            .join(
                CityModel, StudentModel.city_id == CityModel.id
            )  # FK for student's city
        )
        
        if current_user:
            HeightRoleType = None
            hierarchy_level = 100
            for role in current_user.roles:
                if hierarchy_level > role.category_permission.hierarchy_level:
                    HeightRoleType = role.category_permission_id
            
        
            if (HeightRoleType in {PermissionsCategoryEnum.SCHOLARSHIP_ORGANIZATION,PermissionsCategoryEnum.EMBASSY, }
                or ( HeightRoleType == PermissionsCategoryEnum.MINISTRY  and current_user.country.country_iso != 'MA' )
            ):
                query= query.filter(StudentModel.country_id==current_user.country_id)
            
             

        if current_user and user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):

            # subquery = (
            #     db.query(
            #         PaymentModel.student_id,
            #         PaymentModel.fee_id,
            #         func.coalesce(func.sum(PaymentModel.amount), 0).label("total_paid"),
            #     )
            #     .filter(
            #         PaymentModel.status == PaymentStatus.succeeded,
            #         PaymentModel.fee_id == FeeModel.id,
            #         PaymentModel.student_id == StudentModel.id,
            #         FeeModel.applicable_to == ApplicableTo.student,
            #         FeeModel.session_id == setting.session_id,
            #     )
            #     .group_by(PaymentModel.student_id, PaymentModel.fee_id)
            #     .subquery()
            # )

            query = query.join(
                SchoolSiteModel,
                and_(
                    FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id,
                    SchoolSiteModel.school_id == current_user.school_id,
                    StudentFiliereModel.status != ApplicationStatus.pending,
                    StudentFiliereModel.status != ApplicationStatus.invalidated,
                    StudentFiliereModel.status != ApplicationStatus.canceled,

                ),
                
            # ).filter(
            #     #~exists().where(
            #         and_(
            #             FeeModel.id == subquery.c.fee_id,
            #             subquery.c.student_id == StudentModel.id,
            #             subquery.c.total_paid >= FeeModel.amount,
            #         )
            #     #)
            )
        else:
            query = query.join(
                SchoolSiteModel,
                FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id,
            )  # FK for school

        if current_student:
            query = query.filter(StudentModel.id == current_student.id)

        # **Apply search filters**
        if search:
            search_filter = (
                (StudentModel.first_name.ilike(f"%{search}%"))
                | (StudentModel.last_name.ilike(f"%{search}%"))
                | (StudentModel.email.ilike(f"%{search}%"))
                | (StudentModel.phone.ilike(f"%{search}%"))
                | (StudentModel.birth_place.ilike(f"%{search}%"))
                | (StudentModel.identity_number.ilike(f"%{search}%"))
                | (StudentModel.postal_code.ilike(f"%{search}%"))
                | (StudentModel.address.ilike(f"%{search}%"))
                | (cast(StudentModel.gender, String).ilike(f"%{search}%"))
                | (CountryModel.name.ilike(f"%{search}%"))
                | (NationalityModel.name.ilike(f"%{search}%"))
                | (CityModel.name.ilike(f"%{search}%"))
                | (SchoolSiteModel.name.ilike(f"%{search}%"))
                | (FiliereModel.name.ilike(f"%{search}%"))
                | (DomainModel.name.ilike(f"%{search}%"))
                | (TrainingLevelModel.name.ilike(f"%{search}%"))
                | (cast(StudentFiliereModel.status, String).ilike(f"%{search}%"))
                #| (cast(StudentFiliereModel.etat, String).ilike(f"%{search}%"))
            )
            query = query.filter(search_filter)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        student_filieres = query.filter(
            FiliereSchoolSiteSessionModel.session_id == setting.session_id
        ).all()

        return student_filieres
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


def search_student_filieres(
    db: Session,
    search_student_filiere: student_filiere_schemas.SearchStudentFilieresInput,
    skip: int,
    limit: int,
    current_user: user_schemas.User = None,
    current_student: student_schemas.Student = None,
):
    """
    Searches for student filieres based on various filters and sorting options.

    Args:
        db (Session): The database session for interacting with the database.
        search_student_filiere (SearchStudentFilieresInput): The search criteria, including filters for student, filiere, and related fields.
        skip (int, optional): The number of records to skip. Defaults to 0.
        limit (int, optional): The maximum number of records to return. Defaults to 10.

    Returns:
        List[StudentFiliereModel]: A filtered and sorted list of student filieres based on the given search criteria.

    Raises:
        HTTPException:
            - 404: If no session setting is found.
            - 400: If an error occurs during the query, a 400 status code is returned with the error details.
    """
    try:
        # Get the session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")
        
        HeightRoleType = None
        hierarchy_level = 100
        if current_user:
            for role in current_user.roles:
                if hierarchy_level > role.category_permission.hierarchy_level:
                    HeightRoleType = role.category_permission_id

        # Build the base query for searching student filieres with joins to related models
        query = (
            db.query(StudentFiliereModel)
            .join(
                StudentModel, StudentFiliereModel.student_id == StudentModel.id
            )  # FK for student
            .join(
                NationalityModel, StudentModel.nationality_id == NationalityModel.id
            )  # FK for nationality
            .join(
                FiliereSchoolSiteSessionModel,
                StudentFiliereModel.filiere_school_site_session_id
                == FiliereSchoolSiteSessionModel.id,
            )  # FK for filiere_school_site_session
            .join(
                FiliereModel,
                FiliereSchoolSiteSessionModel.filiere_id == FiliereModel.id,
            )  # FK for filiere
            .join(
                TrainingLevelModel,
                FiliereModel.training_level_id == TrainingLevelModel.id,
            )  # FK for training level
            .join(
                DomainModel, FiliereModel.domain_id == DomainModel.id
            )  # FK for domain
            .join(
                CountryModel, NationalityModel.country_id == CountryModel.id
            )  # FK for nationality's country
            .join(
                CityModel, StudentModel.city_id == CityModel.id
            )  # FK for student's city
        )
        
        if current_user and (
            HeightRoleType in {
                PermissionsCategoryEnum.SCHOLARSHIP_ORGANIZATION,
                PermissionsCategoryEnum.EMBASSY,
            }
            or (
                HeightRoleType == PermissionsCategoryEnum.MINISTRY
                and current_user.country.country_iso != 'MA'
            )
        ):
            query= query.filter(StudentModel.country_id==current_user.country_id)

        if current_user and user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):

            # subquery = (
            #     db.query(
            #         PaymentModel.student_id,
            #         PaymentModel.fee_id,
            #         func.coalesce(func.sum(PaymentModel.amount), 0).label("total_paid"),
            #     )
            #     .filter(
            #         PaymentModel.status == PaymentStatus.succeeded,
            #         PaymentModel.fee_id == FeeModel.id,
            #         PaymentModel.student_id == StudentModel.id,
            #         FeeModel.applicable_to == ApplicableTo.student,
            #         FeeModel.session_id == setting.session_id,
            #     )
            #     .group_by(PaymentModel.student_id, PaymentModel.fee_id)
            #     .subquery()
            # )

            query = query.join(
                SchoolSiteModel,
                and_(
                    FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id,
                    SchoolSiteModel.school_id == current_user.school_id,
                    StudentFiliereModel.status != ApplicationStatus.pending,
                    StudentFiliereModel.status != ApplicationStatus.invalidated,
                    StudentFiliereModel.status != ApplicationStatus.canceled,
                ),
            # ).filter(
            #     #~exists().where(
            #         and_(
            #             FeeModel.id == subquery.c.fee_id,
            #             subquery.c.student_id == StudentModel.id,
            #             subquery.c.total_paid >= FeeModel.amount,
            #         )
            #     #)
            )
        else:
            query = query.join(
                SchoolSiteModel,
                FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id,
            )  # FK for school

        if current_student:
            query = query.filter(StudentModel.id == current_student.id)

        # **Apply search filters**
        if search_student_filiere.search:
            search_filter = (
                (StudentModel.first_name.ilike(f"%{search_student_filiere.search}%"))
                | (StudentModel.last_name.ilike(f"%{search_student_filiere.search}%"))
                | (StudentModel.email.ilike(f"%{search_student_filiere.search}%"))
                | (StudentModel.phone.ilike(f"%{search_student_filiere.search}%"))
                | (StudentModel.birth_place.ilike(f"%{search_student_filiere.search}%"))
                | (
                    StudentModel.identity_number.ilike(
                        f"%{search_student_filiere.search}%"
                    )
                )
                | (StudentModel.postal_code.ilike(f"%{search_student_filiere.search}%"))
                | (StudentModel.address.ilike(f"%{search_student_filiere.search}%"))
                | (
                    cast(StudentModel.gender, String).ilike(
                        f"%{search_student_filiere.search}%"
                    )
                )
                | (CountryModel.name.ilike(f"%{search_student_filiere.search}%"))
                | (NationalityModel.name.ilike(f"%{search_student_filiere.search}%"))
                | (CityModel.name.ilike(f"%{search_student_filiere.search}%"))
                | (SchoolSiteModel.name.ilike(f"%{search_student_filiere.search}%"))
                | (FiliereModel.name.ilike(f"%{search_student_filiere.search}%"))
                | (DomainModel.name.ilike(f"%{search_student_filiere.search}%"))
                | (TrainingLevelModel.name.ilike(f"%{search_student_filiere.search}%"))
                | (
                    cast(StudentFiliereModel.status, String).ilike(
                        f"%{search_student_filiere.search}%"
                    )
                )
                # | (
                #     cast(StudentFiliereModel.etat, String).ilike(
                #         f"%{search_student_filiere.search}%"
                #     )
                # )
            )
            query = query.filter(search_filter)

        # Apply filters for specific fields if provided
        if search_student_filiere.student_id:
            query = query.filter(StudentModel.id == search_student_filiere.student_id)
        if search_student_filiere.gender:
            query = query.filter(StudentModel.gender == search_student_filiere.gender)
        if search_student_filiere.country_id:
            query = query.filter(
                NationalityModel.country_id == search_student_filiere.country_id
            )
        if search_student_filiere.nationality_id:
            query = query.filter(
                StudentModel.nationality_id == search_student_filiere.nationality_id
            )
        if search_student_filiere.city_id:
            query = query.filter(StudentModel.city_id == search_student_filiere.city_id)
        if search_student_filiere.school_site_id:
            query = query.filter(
                SchoolSiteModel.id == search_student_filiere.school_site_id
            )
        if search_student_filiere.filiere_id:
            query = query.filter(
                FiliereSchoolSiteSessionModel.filiere_id
                == search_student_filiere.filiere_id
            )
        if search_student_filiere.domain_id:
            query = query.filter(
                FiliereModel.domain_id == search_student_filiere.domain_id
            )
        if search_student_filiere.training_level_id:
            query = query.filter(
                FiliereModel.training_level_id
                == search_student_filiere.training_level_id
            )
        if search_student_filiere.status:
            query = query.filter(
                StudentFiliereModel.status == search_student_filiere.status
            )
        # if search_student_filiere.etat:
        #     query = query.filter(
        #         StudentFiliereModel.etat == search_student_filiere.etat
        #     )
        if search_student_filiere.validated_by_id:
            query = query.filter(
                StudentFiliereModel.validated_by_id
                == search_student_filiere.validated_by_id
            )

        # Ensure the query is filtered by the current session
        query = query.filter(
            FiliereSchoolSiteSessionModel.session_id == setting.session_id
        )

        # Sorting logic based on the column specified
        if search_student_filiere.sort_by == "student":
            column = getattr(StudentModel, "first_name", None)
        elif search_student_filiere.sort_by == "gender":
            column = getattr(StudentModel, "gender", None)
        elif search_student_filiere.sort_by == "country":
            column = getattr(CountryModel, "name", None)
        elif search_student_filiere.sort_by == "nationality":
            column = getattr(NationalityModel, "name", None)
        elif search_student_filiere.sort_by == "city":
            column = getattr(CityModel, "name", None)
        elif search_student_filiere.sort_by == "school":
            column = getattr(SchoolSiteModel, "name", None)
        elif search_student_filiere.sort_by == "filiere":
            column = getattr(FiliereModel, "name", None)
        elif search_student_filiere.sort_by == "domain":
            column = getattr(DomainModel, "name", None)
        elif search_student_filiere.sort_by == "training_level":
            column = getattr(TrainingLevelModel, "order", None)
        elif search_student_filiere.sort_by == "status":
            column = getattr(StudentFiliereModel, "status", None)
        elif search_student_filiere.sort_by == "etat":
            column = getattr(StudentFiliereModel, "etat", None)
        elif search_student_filiere.sort_by == "validated_by":
            column = getattr(UserModel, "first_name", None)

        # Apply sorting direction
        if search_student_filiere.order == "asc":
            query = query.order_by(asc(column))
        elif search_student_filiere.order == "desc":
            query = query.order_by(desc(column))

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        if current_user and user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
            query = query.filter(SchoolSiteModel.school_id == current_user.school_id)

        if current_student:
            query = query.filter(StudentModel.id == current_student.id)

        # Execute the query with pagination
        student_filieres = query.all()

        return student_filieres
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()
        error_trace = traceback.format_exc()

        raise HTTPException(status_code=400, detail=str(error_trace))

def get_student_filiere(db: Session, student_filiere_id: int):
    """
    Retrieves a specific Student Filiere record by its ID.

    Args:
        db (Session): The database session for querying the database.
        student_filiere_id (int): The ID of the Student Filiere to retrieve.

    Returns:
        StudentFiliereModel: The retrieved Student Filiere record.

    Raises:
        HTTPException:
            - 404: If the Student Filiere is not found.
            - 400: If an error occurs during the query, a 400 status code is returned with the error details.
    """
    try:
        # Query for the Student Filiere by ID
        db_student_filiere = (
            db.query(StudentFiliereModel)
            .filter(StudentFiliereModel.id == student_filiere_id)
            .first()
        )

        # Check if the Student Filiere exists
        if db_student_filiere is None:
            raise HTTPException(status_code=404, detail="Student Filiere not found")

        return db_student_filiere
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction if an error occurs and raise an HTTPException
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def delete_student_filiere(db: Session, student_filiere_id: int):
    """
    Deletes a specific Student Filiere record by its ID if it is in 'pending' status.

    Args:
        db (Session): The database session for interacting with the database.
        student_filiere_id (int): The ID of the Student Filiere to delete.

    Returns:
        bool: Returns True if the deletion was successful.

    Raises:
        HTTPException:
            - 404: If the Student Filiere is not found or if its status is not 'pending'.
            - 400: If an error occurs during the deletion, a 400 status code is returned with the error details.
    """
    try:
        # Check if the Student Filiere exists
        if not db.query(StudentFiliereModel).filter_by(id=student_filiere_id).first():
            raise HTTPException(status_code=404, detail="Student Filiere not found")

        # Retrieve the Student Filiere and check its status
        student_filiere = (
            db.query(StudentFiliereModel).filter_by(id=student_filiere_id).first()
        )
        if student_filiere.status == ApplicationStatus.final_choice or student_filiere.status == ApplicationStatus.enrolled:
            raise HTTPException(status_code=404, detail="Cannot delete this request")

        notification_setting = (
            db.query(NotificationSettingModel)
            .filter(NotificationSettingModel.name == "Registration Application Deleted")
            .first()
        )

        # Send a notification to the admin, and school site selected
        title = "Application for registration"
        message = f"Application for registration of student '{student_filiere.student.first_name} {student_filiere.student.last_name}' as a “{student_filiere.filiere.training_level.name}” in the “{student_filiere.filiere.name}” filiere in the '{student_filiere.filiere_school_site_session.school_site.name}' school site is deleted"
        notification_title = "registration_deleted_title"
        notification_message = "registration_deleted_message"

        notification_variables = {
            "first_name": student_filiere.student.first_name,
            "last_name": student_filiere.student.last_name,
            "training_level": student_filiere.filiere.training_level.name,
            "filiere_name": student_filiere.filiere.name,
            "school_site": student_filiere.filiere_school_site_session.school_site.name
        }

        # Fetch the 'school' role from the database
        school_role = (
            db.query(RoleModel).filter(RoleModel.category_permission_id == PermissionsCategoryEnum.SCHOOL_ADMIN).first()
        )

        # Retrieve the users who are either admins or the school user
        users = (
            db.query(UserModel)
            .join(user_roles)
            .filter(
                or_(
                    user_roles.c.role_id != school_role.id,
                    UserModel.school_id
                    == student_filiere.filiere_school_site_session.school_site.school_id,
                )
            )
            .all()
        )

        if notification_setting:
            if notification_setting.default_enable_push:
                # Create in-app notification
                notification = NotificationModel(
                    title=notification_title,
                    message=notification_message,
                    variables=notification_variables,
                    sent_at=func.now(),
                )
                db.add(notification)  # Add the notification to the database session
                db.commit()  # Commit the transaction to save the notification
                db.refresh(
                    notification
                )  # Refresh the notification instance to update it with the generated ID

                if users:
                    # Create user notifications
                    for user in users:
                        user_notification = UserNotificationModel(
                            user_id=user.id, notification_id=notification.id
                        )
                        db.add(user_notification)
                        # Email logic

                        db.commit()

            if notification_setting.default_enable_email:
                # send mail to users for send notification
                if users:
                    for user in users:
                        send_email(user.email, title, message)

            if notification_setting.default_enable_sms:
                # send sms to users for send notification
                if users:
                    for user in users:
                        send_sms(user.phone, message)

        # Send a notification to the student
        title = "Application for registration"
        message = f"Your Application for registration as a “{student_filiere.filiere.training_level.name}” in the “{student_filiere.filiere.name}” filiere in the '{student_filiere.filiere_school_site_session.school_site.name}' school site is deleted"
        notification_title = "registration_deleted_title"
        notification_message = "student_registration_deleted_message"

        notification_variables = {
            "training_level": student_filiere.filiere.training_level.name,
            "filiere_name": student_filiere.filiere.name,
            "school_site": student_filiere.filiere_school_site_session.school_site.name
        }

        # Query the student based on the student ID
        student = (
            db.query(StudentModel)
            .filter(StudentModel.id == student_filiere.student_id)
            .first()
        )

        if notification_setting:
            if notification_setting.default_enable_push:
                # Create in-app notification
                notification = NotificationModel(
                    title=notification_title,
                    message=notification_message,
                    variables=notification_variables,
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
                db.add(
                    student_notification
                )  # Add the student notification to the session

            if notification_setting.default_enable_email:
                # send mail to student for send notification
                send_email(student.email, title, message)

            if notification_setting.default_enable_sms:
                # send sms to student for send notification
                send_sms(student.phone, message)

        # Delete the Student Filiere and commit the changes
        db.delete(student_filiere)

        db.commit()
        return True
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction if an error occurs and raise an HTTPException
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def delete_multiple_student_filieres(
    db: Session, student_filiere: student_filiere_schemas.DeleteStudentFiliereInput
):
    """
    Deletes multiple Student Filiere records based on a list of IDs.

    Args:
        db (Session): The database session for querying and modifying the database.
        student_filiere (student_filiere_schemas.DeleteStudentFiliereInput):
            Input schema containing a list of Student Filiere IDs to delete.

    Returns:
        bool: Returns True if the deletion of all specified records was successful.

    Raises:
        HTTPException:
            - 404: If no Student Filiere records are found with the provided IDs.
            - 404: If any of the records are not in 'pending' status, preventing deletion.
            - 400: If an error occurs during the deletion process, with the error details provided.
    """
    try:
        # Query for the Student Filiere records with the given IDs
        student_filieres_to_delete = (
            db.query(StudentFiliereModel)
            .filter(StudentFiliereModel.id.in_(student_filiere.ids))
            .all()
        )

        # Check if any records were found
        if not student_filieres_to_delete:
            raise HTTPException(
                status_code=404, detail="No Student Filiere found with the given IDs"
            )

        # Loop through each record and delete it if the status is 'pending'
        for student_filiere_to_delete in student_filieres_to_delete:
            if student_filiere_to_delete.status != ApplicationStatus.pending:
                raise HTTPException(
                    status_code=404,
                    detail="Cannot delete this request due to its status",
                )

            notification_setting = (
                db.query(NotificationSettingModel)
                .filter(
                    NotificationSettingModel.name == "Registration Application Deleted"
                )
                .first()
            )

            # Send a notification to the admin, and school site selected
            notification_title = "Application for registration"
            notification_message = f"Application for registration of student '{student_filiere_to_delete.student.first_name} {student_filiere_to_delete.student.last_name}' as a “{student_filiere_to_delete.filiere.training_level.name}” in the “{student_filiere_to_delete.filiere.name}” filiere  in the '{student_filiere.filiere_school_site_session.school_site.name}' school site is deleted"

            # Fetch the 'school' role from the database
            school_role = (
                db.query(RoleModel).filter(RoleModel.category_permission_id == PermissionsCategoryEnum.SCHOOL_ADMIN).first()
            )

            # Retrieve the users who are either admins or the school user
            users = (
                db.query(UserModel)
                .join(user_roles)
                .filter(
                    or_(
                        user_roles.c.role_id != school_role.id,
                        UserModel.school_id
                        == student_filiere.filiere_school_site_session.school_site.school_id,
                    )
                )
                .all()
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

                if users:
                    # Create user notifications
                    for user in users:
                        user_notification = UserNotificationModel(
                            user_id=user.id, notification_id=notification.id
                        )
                        db.add(user_notification)
                        # Email logic

                        db.commit()

            if notification_setting.default_enable_email:
                # send mail to users for send notification
                if users:
                    for user in users:
                        send_email(user.email, notification_title, notification_message)

            if notification_setting.default_enable_sms:
                # send sms to users for send notification
                if users:
                    for user in users:
                        send_sms(user.phone, notification_message)

            # Send a notification to student
            notification_title = "Application for registration"
            notification_message = f"Your Application for registration as a “{student_filiere.filiere.training_level.name}” in the “{student_filiere.filiere.name}” filiere  in the '{student_filiere.filiere_school_site_session.school_site.name}' school site is deleted"

            # Query the student based on the student ID
            student = (
                db.query(StudentModel)
                .filter(StudentModel.id == student_filiere.student_id)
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
                    db.add(
                        student_notification
                    )  # Add the student notification to the session

                if notification_setting.default_enable_email:
                    # send mail to student for send notification
                    send_email(student.email, notification_title, notification_message)

                if notification_setting.default_enable_sms:
                    # send sms to student for send notification
                    send_sms(student.phone, notification_message)

            # Perform the delete operation
            db.delete(student_filiere_to_delete)

        # Commit the changes after successful deletion of all records
        db.commit()
        return True
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error and raise an HTTPException
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def change_student_filiere_status(
    db: Session,
    student_filiere_id: int,
    student_filiere: student_filiere_schemas.StudentFiliereStatusInput,
    current_user:user_schemas.User
):
    """
    Updates the status of a specific Student Filiere record.

    Args:
        db (Session): The database session for querying and modifying the database.
        student_filiere_id (int): The ID of the Student Filiere record to update.
        student_filiere (student_filiere_schemas.StudentFiliereStatusInput):
            Input schema containing the new status to set for the Student Filiere.

    Returns:
        StudentFiliereModel: The updated Student Filiere record after the status change.

    Raises:
        HTTPException:
            - 404: If no Student Filiere record is found with the given ID.
            - 404: If the status of the record is not 'pending', preventing a status change.
            - 400: If an error occurs during the status update process, with the error details provided.
    """
    try:
        # Check if the Student Filiere record exists by ID
        if (
            not db.query(StudentFiliereModel)
            .filter(StudentFiliereModel.id == student_filiere_id)
            .first()
        ):
            raise HTTPException(status_code=404, detail="Student filiere not found")

        # Fetch the Student Filiere record
        db_student_filiere = (
            db.query(StudentFiliereModel)
            .filter(StudentFiliereModel.id == student_filiere_id)
            .first()
        )

        # Check if the status is 'pending', only allowing status change for pending requests
        # if db_student_filiere.status != Status.pending:
        #     raise HTTPException(
        #         status_code=404, detail="Cannot change the status of this request"
        #     )

        # Update the status with the new value provided in the input
        db_student_filiere.status = student_filiere.status

        # Check if the new status is 'invalidated'
        if student_filiere.status == ApplicationStatus.invalidated:
            # Ensure that at least one of invalidation_reason or motif_id is provided
            if not student_filiere.invalidation_reason and not student_filiere.motif_id:
                raise HTTPException(
                    status_code=400, 
                    detail="Please provide either a reason for invalidation or a motif ID"
                )  # Raise an error if neither is provided
                
        # Check if the new status is 'rejected'
        if student_filiere.status == ApplicationStatus.rejected:
            # Ensure that at least one of rejectionn_reason or motif_id is provided
            if not student_filiere.rejection_reason and not student_filiere.motif_id:
                raise HTTPException(
                    status_code=400, 
                    detail="Please provide either a reason for rejection or a motif ID"
                )  # Raise an error if neither is provided

        # Update the status, invalidation reason, and motif_id (if present)
        db_student_filiere.status = student_filiere.status
        db_student_filiere.invalidation_reason = student_filiere.invalidation_reason
        db_student_filiere.motif_id = student_filiere.motif_id  # Save the motif_id if provided
        db_student_filiere.rejection_reason = student_filiere.rejection_reason
        
        

        # Commit the changes and refresh the record
        db.commit()
        db.refresh(db_student_filiere)

        notification_setting = (
            db.query(NotificationSettingModel)
            .filter(NotificationSettingModel.name == "Application Status Updates")
            .first()
        )

        # Send a notification to the admin, and school site selected
        title = "Application for registration"
        if db_student_filiere.status == ApplicationStatus.validated:
            message = f"Application for registration of student '{db_student_filiere.student.first_name} {db_student_filiere.student.last_name}' as a “{db_student_filiere.filiere.training_level.name}” in the “{db_student_filiere.filiere.name}” filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site is validated"

        if db_student_filiere.status == ApplicationStatus.invalidated:
            message = f"Application for registration of student '{db_student_filiere.student.first_name} {db_student_filiere.student.last_name}' as a “{db_student_filiere.filiere.training_level.name}” in the “{db_student_filiere.filiere.name}” filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site is invalidated"
            
        if db_student_filiere.status == ApplicationStatus.accepted:
            message = f"Application for registration of student '{db_student_filiere.student.first_name} {db_student_filiere.student.last_name}' as a “{db_student_filiere.filiere.training_level.name}” in the “{db_student_filiere.filiere.name}” filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site is accepted"
 
        if db_student_filiere.status == ApplicationStatus.rejected:
            message = f"Application for registration of student '{db_student_filiere.student.first_name} {db_student_filiere.student.last_name}' as a “{db_student_filiere.filiere.training_level.name}” in the “{db_student_filiere.filiere.name}” filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site is rejected"
        
        if db_student_filiere.status == ApplicationStatus.waitlisted:
            message = f"Application for registration of student '{db_student_filiere.student.first_name} {db_student_filiere.student.last_name}' as a “{db_student_filiere.filiere.training_level.name}” in the “{db_student_filiere.filiere.name}” filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site is added to waiting list"
        
        notification_title = "registration_status_changed_title"

        variables = {
            "first_name": db_student_filiere.student.first_name,
            "last_name": db_student_filiere.student.last_name,
            "training_level": db_student_filiere.filiere.training_level.name,
            "filiere_name": db_student_filiere.filiere.name,
            "school_site": db_student_filiere.filiere_school_site_session.school_site.name
        }

        status_message_map = {
            ApplicationStatus.validated: "registration_validated_message",
            ApplicationStatus.invalidated: "registration_invalidated_message",
            ApplicationStatus.accepted: "registration_accepted_message",
            ApplicationStatus.rejected: "registration_rejected_message",
            ApplicationStatus.waitlisted: "registration_waitlisted_message"
        }

        notification_message = status_message_map.get(db_student_filiere.status)


        # Fetch the 'school' role from the database
        school_role = (
            db.query(RoleModel).filter(RoleModel.category_permission_id == PermissionsCategoryEnum.SCHOOL_ADMIN).first()
        )

        
        
        if db_student_filiere.status == ApplicationStatus.validated or db_student_filiere.status == ApplicationStatus.invalidated :
            # Retrieve the users who are either 
            users = (
                db.query(UserModel)
                .join(user_roles)
                .filter( user_roles.c.role_id != school_role.id)
                .all()
            )
        else:
            # Retrieve the users who are either admins or the school user
            users = (
                db.query(UserModel)
                .join(user_roles)
                .filter(
                    or_(
                        user_roles.c.role_id != school_role.id,
                        UserModel.school_id
                        == db_student_filiere.filiere_school_site_session.school_site.school_id,
                    )
                )
                .all()
            )
            

        if notification_setting:
            if notification_setting.default_enable_push:
                # Create in-app notification
                notification = NotificationModel(
                    title=notification_title,
                    message=notification_message,
                    variables=variables,
                    sent_at=func.now(),
                )
                db.add(notification)  # Add the notification to the database session
                db.commit()  # Commit the transaction to save the notification
                db.refresh(
                    notification
                )  # Refresh the notification instance to update it with the generated ID

                if users:
                    # Create user notifications
                    for user in users:
                        user_notification = UserNotificationModel(
                            user_id=user.id, notification_id=notification.id
                        )
                        db.add(user_notification)
                        # Email logic

                        db.commit()

            if notification_setting.default_enable_email:
                # send mail to users for send notification
                if users:
                    for user in users:
                        send_email(user.email, title, message)

            if notification_setting.default_enable_sms:
                # send sms to users for send notification
                if users:
                    for user in users:
                        send_sms(user.phone, message)

        # Send a notification to the student
        if db_student_filiere.status == ApplicationStatus.validated:
            message = f"Your Application for registration  as a “{db_student_filiere.filiere.training_level.name}” in the “{db_student_filiere.filiere.name}” filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site is validated"

        if db_student_filiere.status == ApplicationStatus.invalidated:
            message = f"Your Application for registration as a “{db_student_filiere.filiere.training_level.name}” in the “{db_student_filiere.filiere.name}” filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site is invalidated"
            
        if db_student_filiere.status == ApplicationStatus.accepted:
            message = f"Your Application for registration as a “{db_student_filiere.filiere.training_level.name}” in the “{db_student_filiere.filiere.name}” filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site is accepted"
 
        if db_student_filiere.status == ApplicationStatus.rejected:
            message = f"Your Application for registration as a “{db_student_filiere.filiere.training_level.name}” in the “{db_student_filiere.filiere.name}” filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site is rejected"
        
        if db_student_filiere.status == ApplicationStatus.waitlisted:
            message = f"Your Application for registration as a “{db_student_filiere.filiere.training_level.name}” in the “{db_student_filiere.filiere.name}” filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site is added to waiting list"
        
        notification_title = "registration_status_changed_title"
      
        variables = {
           "training_level": db_student_filiere.filiere.training_level.name,
            "filiere_name": db_student_filiere.filiere.name,
            "school_site": db_student_filiere.filiere_school_site_session.school_site.name
        }

        status_messages = {
            ApplicationStatus.validated: "your_registration_validated_message",
            ApplicationStatus.invalidated: "your_registration_invalidated_message",
            ApplicationStatus.accepted: "your_registration_accepted_message",
            ApplicationStatus.rejected: "your_registration_rejected_message",
            ApplicationStatus.waitlisted: "your_registration_waitlisted_message"
        }

        notification_message = status_messages.get(db_student_filiere.status)

        # Query the student based on the student ID
        student = (
            db.query(StudentModel)
            .filter(StudentModel.id == db_student_filiere.student_id)
            .first()
        )

        if notification_setting:
            if notification_setting.default_enable_push:
                # Create in-app notification
                notification = NotificationModel(
                    title=notification_title,
                    message=notification_message,
                    sent_at=func.now(),
                    variables=variables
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
                db.add(
                    student_notification
                )  # Add the student notification to the session

            if notification_setting.default_enable_email:
                # send mail to student for send notification
                send_email(student.email, title, message)

            if notification_setting.default_enable_sms:
                # send sms to student for send notification
                send_sms(student.phone, message)

        return db_student_filiere
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error and raise an HTTPException
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def confirmed_choice_student_filiere(db: Session, student_filiere_id: int):
    try:
        # Retrieve session settings
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="Session settings not found")

        # Check if the student filiere exists
        db_student_filiere = (
            db.query(StudentFiliereModel)
            .filter(StudentFiliereModel.id == student_filiere_id)
            .first()
        )
        if not db_student_filiere:
            raise HTTPException(status_code=404, detail="Student filiere not found")

        # fee_payment = (
        #     db.query(PaymentModel).join(FeeModel)
        #     .filter(PaymentModel.student_id == db_student_filiere.student_id,FeeModel.category==Category.registration,
        #             FeeModel.session_id==setting.session_id, PaymentModel.status==PaymentStatus.succeeded)
        #     .first()
        # )

        # if not fee_payment:
        #     raise HTTPException(status_code=404, detail="Please settle the payment first.")

        # Check if the status and state are valid for the choice
        if (
            db_student_filiere.status != ApplicationStatus.accepted
           # or db_student_filiere.etat != Etat.request
        ):
            raise HTTPException(status_code=400, detail="Cannot choice this filiere")

        # Check if there is already a choice for this student
        existing_choice = (
            db.query(StudentFiliereModel)
            .filter(
                StudentFiliereModel.student_id == db_student_filiere.student_id,
                or_(
                    StudentFiliereModel.status == ApplicationStatus.final_choice,
                    StudentFiliereModel.status == ApplicationStatus.enrolled,
                ),
            )
            .first()
        )

        if existing_choice:
            raise HTTPException(
                status_code=400,
                detail="There is already a confirmed choice from this student",
            )

        # Update the student's filiere state to final_choice
        db_student_filiere.status = ApplicationStatus.final_choice

        db.commit()  # Commit the changes
        db.refresh(db_student_filiere)  # Refresh the instance to get the updated values

        notification_setting = (
            db.query(NotificationSettingModel)
            .filter(NotificationSettingModel.name == "Final Registration Choice")
            .first()
        )

        # Send a notification to the admin, and school site selected
        title = "Application for registration"
        message = f"The student {db_student_filiere.student.first_name} {db_student_filiere.student.last_name}  chose the “{db_student_filiere.filiere.name}” Filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site as his final choice"

        notification_title = "registration_final_choice_title"
        notification_message = "registration_final_choice_message"
        notification_variables = {
            "first_name": db_student_filiere.student.first_name,
            "last_name": db_student_filiere.student.last_name,
            "filiere_name": db_student_filiere.filiere.name,
            "school_site": db_student_filiere.filiere_school_site_session.school_site.name
        }
        # Fetch the 'school' role from the database
        school_role = (
            db.query(RoleModel).filter(RoleModel.category_permission_id == PermissionsCategoryEnum.SCHOOL_ADMIN).first()
        )

        # Retrieve the users who are either admins or the school user
        users = (
            db.query(UserModel)
            .join(user_roles)
            .filter(
                or_(
                    user_roles.c.role_id != school_role.id,
                    UserModel.school_id
                    == db_student_filiere.filiere_school_site_session.school_site.school_id,
                )
            )
            .all()
        )

        if notification_setting:
            if notification_setting.default_enable_push:
                # Create in-app notification
                notification = NotificationModel(
                    title=notification_title,
                    message=notification_message,
                    variables=notification_variables,
                    sent_at=func.now(),
                )
                db.add(notification)  # Add the notification to the database session
                db.commit()  # Commit the transaction to save the notification
                db.refresh(
                    notification
                )  # Refresh the notification instance to update it with the generated ID

                if users:
                    # Create user notifications
                    for user in users:
                        user_notification = UserNotificationModel(
                            user_id=user.id, notification_id=notification.id
                        )
                        db.add(user_notification)
                        # Email logic

                        db.commit()

            if notification_setting.default_enable_email:
                # send mail to users for send notification
                if users:
                    for user in users:
                        send_email(user.email, title, message)

            if notification_setting.default_enable_sms:
                # send sms to users for send notification
                if users:
                    for user in users:
                        send_sms(user.phone, message)

        return db_student_filiere  # Return the updated student filiere
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback in case of an error
        raise HTTPException(
            status_code=400, detail=str(e)
        )  # Raise a 400 error with the exception message

def cancel_student_final_choice(db: Session, student_filiere_id: int):
    try:
        # Retrieve session settings
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="Session settings not found")

        # Check if the student filiere exists
        db_student_filiere = (
            db.query(StudentFiliereModel)
            .filter(StudentFiliereModel.id == student_filiere_id)
            .first()
        )
        if not db_student_filiere:
            raise HTTPException(status_code=404, detail="Student filiere not found")


        # Check if the status and state are valid for the choice
        if (
            db_student_filiere.status != ApplicationStatus.final_choice
        ):
            raise HTTPException(status_code=400, detail="Cannot cancel student final choice ")

        # Update the student's filiere state to request
        db_student_filiere.status = ApplicationStatus.accepted

        db.commit()  # Commit the changes
        db.refresh(db_student_filiere)  # Refresh the instance to get the updated values

        notification_setting = (
            db.query(NotificationSettingModel)
            .filter(NotificationSettingModel.name == "Cancel Final Registration Choice")
            .first()
        )
        
        
        title = "Application for registration"
        
        # # Send a notification to the student
        message = f"Your final choice of registration as a '{db_student_filiere.filiere.training_level.name}' in the '{db_student_filiere.filiere.name}' filiere at the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site has been canceled."

        notification_title = "registration_final_choice_canceled_title"
        notification_message = "registration_final_choice_canceled_message"
        notification_variables = {
            "training_level": db_student_filiere.filiere.training_level.name,
            "filiere_name": db_student_filiere.filiere.name,
            "school_site": db_student_filiere.filiere_school_site_session.school_site.name
        }
       
        # Query the student based on the student ID
        student = (
            db.query(StudentModel)
            .filter(StudentModel.id == db_student_filiere.student_id)
            .first()
        )

        if notification_setting:
            if notification_setting.default_enable_push:
                # Create in-app notification
                notification = NotificationModel(
                    title=notification_title,
                    message=notification_message,
                    variables=notification_variables,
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
                db.add(
                    student_notification
                )  # Add the student notification to the session

            if notification_setting.default_enable_email:
                # send mail to student for send notification
                send_email(student.email, title, message)

            if notification_setting.default_enable_sms:
                # send sms to student for send notification
                send_sms(student.phone, message)

        return db_student_filiere  # Return the updated student filiere
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback in case of an error
        raise HTTPException(
            status_code=400, detail=str(e)
        )  # Raise a 400 error with the exception message



def validation_student_final_choice(
    db: Session,
    student_filiere_id: int,
    student_filiere: student_filiere_schemas.StudentFiliereStatusInput,
):

    try:

        # Fetch the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Check if the Student Filiere record exists by ID
        if (
            not db.query(StudentFiliereModel)
            .filter(StudentFiliereModel.id == student_filiere_id)
            .first()
        ):
            raise HTTPException(status_code=404, detail="Student filiere not found")

        # Fetch the Student Filiere record
        db_student_filiere = (
            db.query(StudentFiliereModel)
            .filter(StudentFiliereModel.id == student_filiere_id)
            .first()
        )

        # Check if the status is 'finale_choice'
        if db_student_filiere.status != ApplicationStatus.final_choice and db_student_filiere.status != ApplicationStatus.rejected_registration:
            raise HTTPException(
                status_code=404, detail="Cannot change the Etat of this choice"
            )

        # Update the state of a student filiere based on the provided input
        db_student_filiere.status = (
            student_filiere.status
        )  # Set the new state for the student filiere

        # If the new state is 'rejected_registration', ensure a reason is provided
        if db_student_filiere.status == ApplicationStatus.rejected_registration:
            if (
                not student_filiere.rejection_reason and not  student_filiere.motif_id
            ):  # Check if rejection reason is missing
                raise HTTPException(
                    status_code=404, detail="Please enter the reason for rejection"
                )  # Raise an error if missing
                
                
        if db_student_filiere.status == ApplicationStatus.enrolled:
            
            if (  not student_filiere.receipt_number ):  # Check if receipt number is missing
                raise HTTPException(
                    status_code=404, detail="Please enter the receipt number"
                )  # Raise an error if missing

        # Store the provided rejection reason in the database model
        db_student_filiere.rejection_reason = student_filiere.rejection_reason

        # if db_student_filiere.etat == Etat.approved:
        db_student_filiere.validation_date = date.today()

        # Commit the changes and refresh the record
        db.commit()
        db.refresh(db_student_filiere)

        if db_student_filiere.status == ApplicationStatus.enrolled:
                            
                
            db_student_session = (
                db.query(StudentSessionModel)
                .filter(StudentSessionModel.student_id == db_student_filiere.student_id)
                .filter(StudentSessionModel.session_id == setting.session_id)
                .first()
            )
            if db_student_session:
                db_student_session.filiere_id = db_student_filiere.filiere.id
                db_student_session.school_site_id = (
                    db_student_filiere.filiere_school_site_session.school_site_id
                )
                db_student_session.receipt_number = student_filiere.receipt_number
                db.commit()

            else:

                db_student_session = StudentSessionModel(
                    student_id=db_student_filiere.student_id,
                    session_id=setting.session_id,
                    filiere_id=db_student_filiere.filiere.id,
                    school_site_id=db_student_filiere.filiere_school_site_session.school_site_id,
                    receipt_number = student_filiere.receipt_number
                )

                db.add(db_student_session)
                db.commit()
                db.refresh(db_student_session)

            certificate = (
                db.query(CertificateModel)
                .filter(CertificateModel.short_name == "registration_certificate")
                .first()
            )
            if certificate:
                # Step 5: Check or create/update the StudentCertificate record for the student.
                db_student_certificate = (
                    db.query(StudentCertificateModel)
                    .join(StudentSessionModel)
                    .filter(
                        StudentSessionModel.student_id == db_student_filiere.student_id,
                        StudentSessionModel.session_id == setting.session_id,
                        StudentCertificateModel.certificate_id == certificate.id,
                    )
                    .first()
                )

                if not db_student_certificate:
                    # Create the new certificate content entry
                    db_student_certificate = StudentCertificateModel(
                        student_session_id=db_student_session.id,
                        certificate_id=certificate.id,
                        issue_date=date.today(),
                        certificate_number=generate_certificate_number(db),
                    )

                    # Add the certificate content to the session and commit the transaction
                    db.add(db_student_certificate)
                    db.commit()
                    db.refresh(db_student_certificate)

        notification_setting = (
            db.query(NotificationSettingModel)
            .filter(NotificationSettingModel.name == "Application Status Updates")
            .first()
        )

        # Send a notification to the admin, and school site selected
        title = "Application for registration"
        if db_student_filiere.status == ApplicationStatus.enrolled:
            message = f"The registration of the student {db_student_filiere.student.first_name} {db_student_filiere.student.last_name} as a “{db_student_filiere.filiere.training_level.name}” in “{db_student_filiere.filiere.name}” filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site is confirmed"

        if db_student_filiere.status == ApplicationStatus.rejected_registration:
            message = f"The registration of the student {db_student_filiere.student.first_name} {db_student_filiere.student.last_name} as a “{db_student_filiere.filiere.training_level.name}” in “{db_student_filiere.filiere.name}” filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site is rejected"

        notification_title = "registration_confirmation_title"

        variables = {
            "first_name": db_student_filiere.student.first_name,
            "last_name": db_student_filiere.student.last_name,
            "training_level": db_student_filiere.filiere.training_level.name,
            "filiere_name": db_student_filiere.filiere.name,
            "school_site": db_student_filiere.filiere_school_site_session.school_site.name
        }

        if db_student_filiere.status == ApplicationStatus.enrolled:
            notification_message = "registration_enrolled_message"

        elif db_student_filiere.status == ApplicationStatus.rejected_registration:
            notification_message = "registration_rejected_registration_message"
    
        # Fetch the 'school' role from the database
        school_role = (
            db.query(RoleModel).filter(RoleModel.category_permission_id == PermissionsCategoryEnum.SCHOOL_ADMIN).first()
        )

        # Retrieve the users who are either admins or the school user
        users = (
            db.query(UserModel)
            .join(user_roles)
            .filter(
                or_(
                    user_roles.c.role_id != school_role.id,
                    UserModel.school_id
                    == db_student_filiere.filiere_school_site_session.school_site.school_id,
                )
            )
            .all()
        )

        if notification_setting:
            if notification_setting.default_enable_push:
                # Create in-app notification
                notification = NotificationModel(
                    title=notification_title,
                    message=notification_message,
                    variables=variables,
                    sent_at=func.now(),
                )
                db.add(notification)  # Add the notification to the database session
                db.commit()  # Commit the transaction to save the notification
                db.refresh(
                    notification
                )  # Refresh the notification instance to update it with the generated ID

                if users:
                    # Create user notifications
                    for user in users:
                        user_notification = UserNotificationModel(
                            user_id=user.id, notification_id=notification.id
                        )
                        db.add(user_notification)
                        # Email logic

                        db.commit()

            if notification_setting.default_enable_email:
                # send mail to users for send notification
                if users:
                    for user in users:
                        send_email(user.email, title, message)

            if notification_setting.default_enable_sms:
                # send sms to users for send notification
                if users:
                    for user in users:
                        send_sms(user.phone, message)

        # Send a notification to the student
        if db_student_filiere.status == ApplicationStatus.enrolled:
            message = f"Your registration  as a “{db_student_filiere.filiere.training_level.name}” in the “{db_student_filiere.filiere.name}” filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site is confirmed"

        if db_student_filiere.status == ApplicationStatus.rejected_registration:
            message = f"Your registration as a “{db_student_filiere.filiere.training_level.name}” in the “{db_student_filiere.filiere.name}” filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site is rejected"

        notification_variables = {
            "training_level": db_student_filiere.filiere.training_level.name,
            "filiere_name": db_student_filiere.filiere.name,
            "school_site": db_student_filiere.filiere_school_site_session.school_site.name
        }

        if db_student_filiere.status == ApplicationStatus.enrolled:
            notification_message = "your_registration_enrolled_message"

        elif db_student_filiere.status == ApplicationStatus.rejected_registration:
            notification_message = "your_registration_rejected_registration_message"
            
        # Query the student based on the student ID
        student = (
            db.query(StudentModel)
            .filter(StudentModel.id == db_student_filiere.student_id)
            .first()
        )

        if notification_setting:
            if notification_setting.default_enable_push:
                # Create in-app notification
                notification = NotificationModel(
                    title=notification_title,
                    message=notification_message,
                    variables=notification_variables,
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
                db.add(
                    student_notification
                )  # Add the student notification to the session

            if notification_setting.default_enable_email:
                # send mail to student for send notification
                send_email(student.email, title, message)

            if notification_setting.default_enable_sms:
                # send sms to student for send notification
                send_sms(student.phone, message)

        return db_student_filiere
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error and raise an HTTPException
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def reject_student_registration_approved(
    db: Session,
    student_filiere_id: int,
    student_filiere: student_filiere_schemas.StudentFiliereStatusInput,
):

    try:

        # Fetch the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Check if the Student Filiere record exists by ID
        if (
            not db.query(StudentFiliereModel)
            .filter(StudentFiliereModel.id == student_filiere_id)
            .first()
        ):
            raise HTTPException(status_code=404, detail="Student filiere not found")

        # Fetch the Student Filiere record
        db_student_filiere = (
            db.query(StudentFiliereModel)
            .filter(StudentFiliereModel.id == student_filiere_id)
            .first()
        )

        # Check if the status is 'finale_choice'
        if db_student_filiere.status == ApplicationStatus.rejected_registration:
            raise HTTPException(
                status_code=404, detail="This registration already rejected"
            )
            
        if db_student_filiere.status == ApplicationStatus.enrolled:
            db_student_session = (
                db.query(StudentSessionModel)
                .filter(StudentSessionModel.student_id == db_student_filiere.student_id)
                .filter(StudentSessionModel.session_id == setting.session_id)
                .first()
            )
            if db_student_session:
                db_student_session.filiere_id = None
                db_student_session.school_site_id = None
                db_student_session.receipt_number = None
                db.commit()

           

            certificate = (
                db.query(CertificateModel)
                .filter(CertificateModel.short_name == "registration_certificate")
                .first()
            )
            if certificate:
                # Step 5: Check or create/update the StudentCertificate record for the student.
                db_student_certificate = (
                    db.query(StudentCertificateModel)
                    .join(StudentSessionModel)
                    .filter(
                        StudentSessionModel.student_id == db_student_filiere.student_id,
                        StudentSessionModel.session_id == setting.session_id,
                        StudentCertificateModel.certificate_id == certificate.id,
                    )
                    .first()
                )

                if not db_student_certificate:
                    # Create the new certificate content entry
                    db_student_certificate = StudentCertificateModel(
                        student_session_id=db_student_session.id,
                        certificate_id=certificate.id,
                        issue_date=date.today(),
                        certificate_number=generate_certificate_number(db),
                    )

                    # Add the certificate content to the session and commit the transaction
                    db.delete(db_student_certificate)
                    db.commit()


        # Update the state of a student filiere based on the provided input
        db_student_filiere.status = (
            student_filiere.status
        )  # Set the new state for the student filiere

        # If the new state is 'rejected', ensure a reason is provided
        if db_student_filiere.status == ApplicationStatus.rejected_registration:
            if (
                not student_filiere.rejection_reason
            ):  # Check if rejection reason is missing
                raise HTTPException(
                    status_code=404, detail="Please enter the reason for rejection"
                )  # Raise an error if missing

        # Store the provided rejection reason in the database model
        db_student_filiere.rejection_reason = student_filiere.rejection_reason

        # if db_student_filiere.etat == Etat.approved:
        db_student_filiere.validation_date = date.today()

        # Commit the changes and refresh the record
        db.commit()
        db.refresh(db_student_filiere)

        
        notification_setting = (
            db.query(NotificationSettingModel)
            .filter(NotificationSettingModel.name == "Application Status Updates")
            .first()
        )

        # Send a notification to the admin, and school site selected
        title = "Application for registration"
        if db_student_filiere.status == ApplicationStatus.enrolled:
            message = f"The registration of the student {db_student_filiere.student.first_name} {db_student_filiere.student.last_name} as a “{db_student_filiere.filiere.training_level.name}” in “{db_student_filiere.filiere.name}” filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site is approved"

        if db_student_filiere.status == ApplicationStatus.rejected_registration:
            message = f"The registration of the student {db_student_filiere.student.first_name} {db_student_filiere.student.last_name} as a “{db_student_filiere.filiere.training_level.name}” in “{db_student_filiere.filiere.name}” filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site is rejected"
        
        notification_title = "registration_confirmation_title"

        notification_variables = {
            "first_name": db_student_filiere.student.first_name,
            "last_name": db_student_filiere.student.last_name,
            "training_level": db_student_filiere.filiere.training_level.name,
            "filiere_name": db_student_filiere.filiere.name,
            "school_site": db_student_filiere.filiere_school_site_session.school_site.name
        }

        if db_student_filiere.status == ApplicationStatus.enrolled:
            notification_message = "registration_approved_message"

        elif db_student_filiere.status == ApplicationStatus.rejected_registration:
            notification_message = "registration_rejected_registration_message"  

        # Fetch the 'school' role from the database
        school_role = (
            db.query(RoleModel).filter(RoleModel.short_name == "school").first()
        )

        # Retrieve the users who are either admins or the school user
        users = (
            db.query(UserModel)
            .join(user_roles)
            .filter(
                or_(
                    user_roles.c.role_id != school_role.id,
                    UserModel.school_id
                    == db_student_filiere.filiere_school_site_session.school_site.school_id,
                )
            )
            .all()
        )

        if notification_setting:
            if notification_setting.default_enable_push:
                # Create in-app notification
                notification = NotificationModel(
                    title=notification_title,
                    message=notification_message,
                    variables=notification_variables,
                    sent_at=func.now(),
                )
                db.add(notification)  # Add the notification to the database session
                db.commit()  # Commit the transaction to save the notification
                db.refresh(
                    notification
                )  # Refresh the notification instance to update it with the generated ID

                if users:
                    # Create user notifications
                    for user in users:
                        user_notification = UserNotificationModel(
                            user_id=user.id, notification_id=notification.id
                        )
                        db.add(user_notification)
                        # Email logic

                        db.commit()

            if notification_setting.default_enable_email:
                # send mail to users for send notification
                if users:
                    for user in users:
                        send_email(user.email, title, message)

            if notification_setting.default_enable_sms:
                # send sms to users for send notification
                if users:
                    for user in users:
                        send_sms(user.phone, message)

        # Send a notification to the student
        # if db_student_filiere.status == ApplicationStatus.enrolled:
        #     notification_message = f"Your registration  as a “{db_student_filiere.filiere.training_level.name}” in the “{db_student_filiere.filiere.name}” filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site is approved"

        # if db_student_filiere.status == ApplicationStatus.rejected_registration:
        #     notification_message = f"Your registration as a “{db_student_filiere.filiere.training_level.name}” in the “{db_student_filiere.filiere.name}” filiere in the '{db_student_filiere.filiere_school_site_session.school_site.name}' school site is rejected"

        notification_variables = {
            "training_level": db_student_filiere.filiere.training_level.name,
            "filiere_name": db_student_filiere.filiere.name,
            "school_site": db_student_filiere.filiere_school_site_session.school_site.name
        }

        if db_student_filiere.status == ApplicationStatus.enrolled:
            notification_message = "your_registration_approved_message"

        elif db_student_filiere.status == ApplicationStatus.rejected_registration:
            notification_message = "your_registration_rejected_message"
            
        # Query the student based on the student ID
        student = (
            db.query(StudentModel)
            .filter(StudentModel.id == db_student_filiere.student_id)
            .first()
        )

        if notification_setting:
            if notification_setting.default_enable_push:
                # Create in-app notification
                notification = NotificationModel(
                    title=notification_title,
                    message=notification_message,
                    variables=notification_variables,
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
                db.add(
                    student_notification
                )  # Add the student notification to the session

            if notification_setting.default_enable_email:
                # send mail to student for send notification
                send_email(student.email, title, message)

            if notification_setting.default_enable_sms:
                # send sms to student for send notification
                send_sms(student.phone, message)

        return db_student_filiere
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error and raise an HTTPException
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def cancel_expired_applications(db: Session):    
    try:
        # Fetch the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            logger.error("No session setting found")
            return "No session setting found"

        now = datetime.utcnow()
    
        expired_apps = (
            db.query(StudentFiliereModel).join(
                FiliereSchoolSiteSessionModel, 
                StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
                )
            .filter(
                or_(
                    and_(
                        StudentFiliereModel.status.in_([
                            ApplicationStatus.validated,
                            ApplicationStatus.final_choice
                        ]),
                        (now - StudentFiliereModel.updated_at) > timedelta(days=setting.institution_validation_deadline),
                    ),
                    and_(
                        StudentFiliereModel.status == ApplicationStatus.accepted,
                        (now - StudentFiliereModel.updated_at) > timedelta(days=setting.student_response_deadline),
                        FiliereSchoolSiteSessionModel.admission_deadline < now
                    )     
                )
            )
            .all()
        )

        for app in expired_apps:
            app.status = ApplicationStatus.canceled

        if expired_apps:
            db.commit()
            logger.info(f"Canceled {len(expired_apps)} expired applications")

        logger.info(f"Canceled {len(expired_apps)} expired applications")
        return f"Canceled {len(expired_apps)} expired applications"
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        logger.error(f"Error canceling expired applications: {str(e)}")
        return f"Error: {str(e)}"
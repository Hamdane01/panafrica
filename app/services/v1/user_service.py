from sqlalchemy.orm import Session
from sqlalchemy import insert, update
from app.models.v1.permissions_category import PermissionsCategory as PermissionsCategoryModel, PermissionsCategoryEnum
from app.models.v1.user import User as UserModel
from app.models.v1.role import Role as RoleModel
from app.models.v1.school import School as SchoolModel
from app.models.v1.city import City as CityModel
from app.models.v1.country import Country as CountryModel
from app.models.v1.permission import Permission as PermissionModel
from app.models.v1.user_role import *
from app.models.v1.role_permission import *
from app.models.v1.filiere import Filiere as FiliereModel
from app.models.v1.access_condition import AccessCondition as AccessConditionModel
from app.models.v1.student_filiere import StudentFiliere as StudentFiliereModel
from app.models.v1.student import Student as StudentModel
from app.models.v1.student_document_provided import (
    StudentDocumentProvided as StudentDocumentProvidedModel,
)
from app.models.v1.student_education_level import (
    StudentEducationLevel as StudentEducationLevelModel,
)
from app.models.v1.student import Student as StudentModel
from app.models.v1.action_history import ActionHistory as ActionHistoryModel
from app.models.v1.billing_info import BillingInfo as BillingInfoModel
from app.models.v1.gallery import Gallery as GalleryModel
from app.models.v1.interview import Interview as InterviewModel
from app.models.v1.payment import Payment as PaymentModel
from app.models.v1.request import Request as RequestModel
from app.models.v1.user_notification import UserNotification as UserNotificationModel
from app.models.v1.school_admin_registration import SchoolAdminRegistrationRequest as SchoolAdminRegistrationRequestModel
from app.models.v1.notification import Notification as NotificationModel
from app.models.v1.website_image import WebsiteImage as WebsiteImageModel
from app.schemas.v1 import user as user_schemas
from app.utils.security import *
from app.utils.config import settings
from fastapi import BackgroundTasks, HTTPException, File, UploadFile
from fastapi.responses import FileResponse
from app.utils.mail_sms import send_email
from app.utils.template_letter import TemplateLetterUtil
from app.utils.enums.template_enum import TemplateEnum
from app.models.v1.template_letter import TemplateLetterType
import os
import uuid
import shutil
from app.utils.helpers import user_email_exists


def create_user(
    db: Session,
    user: user_schemas.UserInput,
    background_tasks: BackgroundTasks,
    current_user=user_schemas.User,
):
    try:
        # Check if the user email already exists
        if user_email_exists(db, user.email):
            raise HTTPException(status_code=400, detail="User email already exists.")

        # Check if the specified role exists
        roles = db.query(RoleModel).filter(RoleModel.id == user.role_id).all()
        if not roles:
            raise HTTPException(status_code=404, detail="No valid role found")

        # Generate and hash the password
        password = generate_password()
        hashed_password = get_password_hash(password)

        # Create a new user instance
        db_user = UserModel(
            first_name=user.first_name,
            last_name=user.last_name,
            email=user.email,
            phone=user.phone,
            address=user.address,
            country_id=user.country_id,
            password=hashed_password,
            created_by_id=current_user.id,
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)

        # Assign roles to the user
        db_user.roles = roles  # Directly assign roles
        db.commit()

        # Prepare email via template system with fallback
        replacements = {
            "first_name": db_user.first_name,
            "last_name": db_user.last_name,
            "email": db_user.email,
            "phone": db_user.phone,
            "login_url": f"{settings.FRONTEnd_URL}/home",
            "password": password,
        }

        subject, body = TemplateLetterUtil.get_letter(
            db,
            TemplateEnum.ACCOUNT_ACCESS_SCHOOL_ADMIN,
            TemplateLetterType.EMAIL,
            replacements,
        )

        # Fallback to hard-coded content if template or subject/body not defined
        if not subject or not body:
            subject = "Accès à votre compte administrateur"
            body = (
                f"<h2>Accès à votre compte</h2>"
                f"<p>Bonjour {db_user.first_name},</p>"
                f"<p>Voici vos informations de connexion pour accéder à la plateforme :</p>"
                f"<p><strong>URL :</strong> {settings.FRONTEnd_URL}/home</p>"
                f"<p><strong>Identifiant :</strong> {db_user.email}</p>"
                f"<p><strong>Mot de passe :</strong> {password}</p>"
            )

        # background_tasks.add_task(send_email, db_user.email, subject, body)
        send_email(db_user.email, subject, body, content_type='html')

        # Send welcome email (school admin)
        try:
            welcome_replacements = {
                "first_name": db_user.first_name,
                "last_name": db_user.last_name,
                "email": db_user.email,
                "login_link": f"{settings.FRONTEnd_URL}/auth-admin/login",
            }
            welcome_subject, welcome_body = TemplateLetterUtil.get_letter(
                db,
                TemplateEnum.WELCOME_REGISTRATION_SCHOOL_ADMIN,
                TemplateLetterType.EMAIL,
                welcome_replacements,
            )
            if not welcome_subject or not welcome_body:
                welcome_subject = "Bienvenue sur Campus Afrique - Administrateur"
                welcome_body = (
                    f"<h2>Bienvenue !</h2>"
                    f"<p>Bonjour {db_user.first_name} {db_user.last_name},</p>"
                    f"<p>Votre compte administrateur a été créé avec succès. Vous pouvez vous connecter à votre espace d'administration.</p>"
                    f"<p><a href=\"{settings.FRONTEnd_URL}/auth-admin/login\">Se connecter</a></p>"
                )
            send_email(db_user.email, welcome_subject, welcome_body, content_type='html')
        except Exception:
            pass
         
        return db_user  # Consider returning a sanitized version
    except HTTPException as e:
        db.rollback()  # Rollback on error
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error
        raise HTTPException(status_code=400, detail=str(e))


def get_users(db: Session, skip: int, limit: int):
    """
    Retrieve a list of users with pagination.

    Args:
        db (Session): The database session.
        skip (int, optional): Number of records to skip (default is 0).
        limit (int, optional): Maximum number of records to return (default is 10).

    Returns:
        dict: A dictionary containing the total count of users and the list of users.
    """
    try:

        query = db.query(UserModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        users = query.all()
        return users
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

def get_user(db: Session, user_id: int):
    """
    Retrieve a user by their ID.

    Args:
        db (Session): The database session.
        user_id (int): The ID of the user to retrieve.

    Returns:
        UserModel: The user object if found.

    Raises:
        HTTPException: If the user is not found.
    """
    try:
        db_user = db.query(UserModel).filter(UserModel.id == user_id).first()
        if db_user is None:
            raise HTTPException(status_code=404, detail="User not found")
        return db_user
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

def get_user_by_school(db: Session, school_id: int):
    """
    Retrieve a user by school ID.

    Args:
        db (Session): The database session.
        school_id (int): The ID of the school to retrieve.

    Returns:
        UserModel: The user object if found.

    Raises:
        HTTPException: If the user is not found.
    """
    try:
        db_user = db.query(UserModel).filter(UserModel.school_id == school_id).first()
        if db_user is None:
            raise HTTPException(status_code=404, detail="User not found")
        return db_user
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

def get_user_by_email(db: Session, email: str):
    return db.query(UserModel).filter(UserModel.email == email).first()

def create_user_by_permission_category(
    db: Session, user: user_schemas.UserInput,permission_category:PermissionsCategoryEnum, current_user=user_schemas.User
):
    """
    Create a new user by permission category for the system.

    Args:
        user (user_schemas.UserInput): The input data for creating the user by permission category,
            including required fields such as name, email, and role.
        db (Session): The database session provided by the dependency injection.

    Returns:
        user_schemas.User: The newly created user object.

    Raises:
        HTTPException: If the user creation fails or any validation issues occur.
    """

    try:
        if user_email_exists(db, user.email):
            raise HTTPException(status_code=400, detail="User email already exists.")

        roles = db.query(RoleModel) \
            .filter(RoleModel.category_permission_id == permission_category) \
            .filter(RoleModel.is_default == True) \
            .all()

            
        country = (
            db.query(CountryModel).filter(CountryModel.id == user.country_id).first()
        )

        if not roles:
            raise HTTPException(status_code=404, detail="No valid role found")

        if not country:
            raise HTTPException(status_code=404, detail="No valid country found")

        password = generate_password()
        hashed_password = get_password_hash(password)
        db_user = UserModel(
            first_name=user.first_name,
            last_name=user.last_name,
            email=user.email,
            phone=user.phone,
            address=user.address,
            country_id=user.country_id,
            password=hashed_password,
            created_by_id=current_user.id,
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)

        # Clear existing roles and add new ones
        db_user.roles = []
        db_user.roles.extend(roles)
        db.commit()

        # Parameters for the email
        subject = "Login Credential"
        body = f"Hello {db_user.first_name}, your login details for Url: {settings.FRONTEnd_URL}/home \nUsername: {db_user.email} Password: {password}"

        # Send the email in the background
        send_email(db_user.email, subject, body)
        # background_tasks.add_task(send_email, db_user.email, subject, body)

        return db_user
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
# def create_agent_user(
#     db: Session, user: user_schemas.UserInput, current_user=user_schemas.User
# ):
#     """
#     Create a new agent user for the system.

#     Args:
#         user (user_schemas.UserInput): The input data for creating the agent user,
#             including required fields such as name, email, and role.
#         db (Session): The database session provided by the dependency injection.

#     Returns:
#         user_schemas.User: The newly created user object.

#     Raises:
#         HTTPException: If the user creation fails or any validation issues occur.
#     """

#     try:
#         if user_email_exists(db, user.email):
#             raise HTTPException(status_code=400, detail="User email already exists.")

#         roles = db.query(RoleModel) \
#             .filter(RoleModel.category_permission_id == PermissionsCategoryEnum.TLS_AGENT) \
#             .filter(RoleModel.is_default == True) \
#             .all()

            
#         country = (
#             db.query(CountryModel).filter(CountryModel.id == user.country_id).first()
#         )

#         if not roles:
#             raise HTTPException(status_code=404, detail="No valid role found")

#         if not country:
#             raise HTTPException(status_code=404, detail="No valid country found")

#         password = generate_password()
#         hashed_password = get_password_hash(password)
#         db_user = UserModel(
#             first_name=user.first_name,
#             last_name=user.last_name,
#             email=user.email,
#             phone=user.phone,
#             address=user.address,
#             country_id=user.country_id,
#             password=hashed_password,
#             created_by_id=current_user.id,
#         )
#         db.add(db_user)
#         db.commit()
#         db.refresh(db_user)

#         # Clear existing roles and add new ones
#         db_user.roles = []
#         db_user.roles.extend(roles)
#         db.commit()

#         # Parameters for the email
#         subject = "Login Credential"
#         body = f"Hello {db_user.first_name}, your login details for Url: {settings.FRONTEnd_URL}/home \nUsername: {db_user.email} Password: {password}"

#         # Send the email in the background
#         send_email(db_user.email, subject, body)
#         # background_tasks.add_task(send_email, db_user.email, subject, body)

#         return db_user
#     except HTTPException as e:
#         db.rollback()
#         raise e
#     except Exception as e:
#         db.rollback()
#         raise HTTPException(status_code=400, detail=str(e))

def create_school_user(
    db: Session,
    school_user: user_schemas.SchoolUserInput,
    background_tasks: BackgroundTasks,
    current_user=user_schemas.User,
):
    """
    Create a new school user and associated school record in the database.

    This function checks if the provided email already exists, verifies the roles, country,
    and city, generates a password for the user, and sends the login credentials via email.

    Args:
        db (Session): The database session.
        school_user (user_schemas.SchoolUserInput): The input schema containing school user details.
        background_tasks (BackgroundTasks): Background task manager for sending emails.

    Returns:
        UserModel: The newly created user object.

    Raises:
        HTTPException: If the email already exists, or if the role, country, or city cannot be found.
    """
    try:
        if user_email_exists(db, school_user.email):
            raise HTTPException(status_code=400, detail="User email already exists.")

        roles = db.query(RoleModel) \
            .filter(RoleModel.category_permission_id == PermissionsCategoryEnum.SCHOOL_ADMIN) \
            .filter(RoleModel.is_default == True) \
            .all()
            
        country = (
            db.query(CountryModel)
            .filter(CountryModel.id == school_user.country_id)
            .first()
        )
        school_country = (
            db.query(CountryModel)
            .filter(CountryModel.id == school_user.school_country_id)
            .first()
        )
        school_city = (
            db.query(CityModel)
            .filter(
                CityModel.id == school_user.school_city_id,
                CityModel.country_id == school_user.school_country_id,
            )
            .first()
        )

        if not roles:
            raise HTTPException(status_code=404, detail="No valid role found")

        if not country:
            raise HTTPException(status_code=404, detail="No valid country found")

        if school_user.school_name:

            if not school_user.school_email:
                raise HTTPException(status_code=404, detail="School Email is Required")

            if not school_user.school_phone:
                raise HTTPException(status_code=404, detail="School Phone is Required")

            if not school_country:
                raise HTTPException(
                    status_code=404, detail="No valid school country found"
                )

            if not school_city:
                raise HTTPException(status_code=404, detail="No valid school city found")

        password = generate_password()
        hashed_password = get_password_hash(password)
        db_user = UserModel(
            first_name=school_user.first_name,
            last_name=school_user.last_name,
            email=school_user.email,
            phone=school_user.phone,
            address=school_user.address,
            country_id=school_user.country_id,
            password=hashed_password,
            created_by_id=current_user.id,
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)

        if school_user.school_name:
            db_school = SchoolModel(
                name=school_user.school_name,
                email=school_user.school_email,
                phone=school_user.school_phone,
                type=school_user.type,
                city_id=school_user.school_city_id,
                country_id=school_user.school_country_id,
                user_id=db_user.id,
            )
            db.add(db_school)
            db.commit()
            db.refresh(db_school)

        # Clear existing roles and add new ones
        db_user.roles = []
        db_user.roles.extend(roles)
        db_user.school_id=db_school.type
        db.commit()

        # Parameters for the email
        subject = "Login Credential"
        body = f"Hello {db_user.first_name}, your login details for Url: {settings.FRONTEnd_URL}/home \nUsername: {db_user.email} Password: {password}"

        # Send the email in the background
        send_email(db_user.email, subject, body)
        # background_tasks.add_task(send_email, db_user.email, subject, body)

        return db_user
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
def register_school_user(
    db: Session,
    school_user: user_schemas.SchoolUserInput,
):
    """
    Create a new school user and associated school record in the database.

    This function checks if the provided email already exists, verifies the roles, country,
    and city, generates a password for the user, and sends the login credentials via email.

    Args:
        db (Session): The database session.
        school_user (user_schemas.SchoolUserInput): The input schema containing school user details.

    Returns:
        UserModel: The newly created user object.

    Raises:
        HTTPException: If the email already exists, or if the role, country, or city cannot be found.
    """
    try:
        if user_email_exists(db, school_user.email):
            raise HTTPException(status_code=400, detail="User email already exists.")

        roles = db.query(RoleModel).filter(RoleModel.category_permission_id == PermissionsCategoryEnum.SCHOOL_ADMIN).filter(RoleModel.is_default == True).all()
        country = (
            db.query(CountryModel)
            .filter(CountryModel.id == school_user.country_id)
            .first()
        )
        school_country = (
            db.query(CountryModel)
            .filter(CountryModel.id == school_user.school_country_id)
            .first()
        )
        school_city = (
            db.query(CityModel)
            .filter(
                CityModel.id == school_user.school_city_id,
                CityModel.country_id == school_user.school_country_id,
            )
            .first()
        )

        if not roles:
            raise HTTPException(status_code=404, detail="No valid role found")

        if not country:
            raise HTTPException(status_code=404, detail="No valid country found")

        if school_user.school_name:

            if not school_user.school_email:
                raise HTTPException(status_code=404, detail="School Email is Required")

            if not school_user.school_phone:
                raise HTTPException(status_code=404, detail="School Phone is Required")

            if not school_country:
                raise HTTPException(
                    status_code=404, detail="No valid school country found"
                )

            if not school_city:
                raise HTTPException(status_code=404, detail="No valid school city found")

        password = generate_password()
        hashed_password = get_password_hash(password)
        db_user = UserModel(
            first_name=school_user.first_name,
            last_name=school_user.last_name,
            email=school_user.email,
            phone=school_user.phone,
            address=school_user.address,
            country_id=school_user.country_id,
            password=hashed_password,
            is_active=False,
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)

        if school_user.school_name:
            db_school = SchoolModel(
                name=school_user.school_name,
                email=school_user.school_email,
                phone=school_user.school_phone,
                type=school_user.type,
                city_id=school_user.school_city_id,
                country_id=school_user.school_country_id,
                user_id=db_user.id,
            )
            db.add(db_school)
            db.commit()
            db.refresh(db_school)

        # Clear existing roles and add new ones
        db_user.roles = []
        db_user.roles.extend(roles)
        db.commit()

        # Parameters for the email
        subject = "Login Credential"
        body = f"Hello {db_user.first_name}, your login details for Url: {settings.FRONTEnd_URL}/home \nUsername: {db_user.email} Password: {password}"

        # Send the email in the background
        send_email(db_user.email, subject, body)
        # background_tasks.add_task(send_email, db_user.email, subject, body)

        return db_user
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

def get_active_users(db: Session, skip: int, limit: int):
    """
    Retrieve a list of active users from the database.

    This function fetches users who are marked as active, allowing for pagination
    through the skip and limit parameters.

    Args:
        db (Session): The database session.
        skip (int, optional): Number of users to skip for pagination. Defaults to 0.
        limit (int, optional): Maximum number of users to return. Defaults to 10.

    Returns:
        List[UserModel]: A list of active UserModel objects.

    Raises:
        HTTPException: If an error occurs during the database query.
    """
    try:

        query = db.query(UserModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        active_users = query.filter(UserModel.is_active == True).all()
        return active_users
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

def get_disable_users(db: Session, skip: int, limit: int):
    """
    Retrieve a list of disabled (inactive) users from the database.

    This function fetches users who are marked as inactive, allowing for pagination
    through the skip and limit parameters.

    Args:
        db (Session): The database session.
        skip (int, optional): Number of users to skip for pagination. Defaults to 0.
        limit (int, optional): Maximum number of users to return. Defaults to 10.

    Returns:
        List[UserModel]: A list of disabled UserModel objects.

    Raises:
        HTTPException: If an error occurs during the database query.
    """
    try:

        query = db.query(UserModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        disabled_users = query.filter(UserModel.is_active == False).all()
        return disabled_users
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
def get_users_by_permission_category(db: Session, search: str, permission_category:PermissionsCategoryEnum, skip: int, limit: int):
    """
    Retrieve a list of users by permissions category from the database.

    This function fetches users who are marked as inactive, allowing for pagination
    through the skip and limit parameters.

    Args:
        db (Session): The database session.
        skip (int, optional): Number of users to skip for pagination. Defaults to 0.
        limit (int, optional): Maximum number of users to return. Defaults to 10.

    Returns:
        List[UserModel]: A list of school UserModel objects.

    Raises:
        HTTPException: If an error occurs during the database query.
    """
    try:

        query = (
            db.query(UserModel)
            .join(user_roles, UserModel.id == user_roles.c.user_id)
            .join(RoleModel, user_roles.c.role_id == RoleModel.id)
            .filter(RoleModel.category_permission_id == permission_category)
        )
        
        if search is not None:
            query = query.filter(
                (UserModel.first_name.ilike(f"%{search}%"))
                | (UserModel.last_name.ilike(f"%{search}%"))
                | (UserModel.email.ilike(f"%{search}%"))
                | (UserModel.phone.ilike(f"%{search}%"))
            )


        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        users = query.all()
        return users
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))   



def search_users(
    db: Session, search_user: user_schemas.SearchUsersInput, skip: int, limit: int
):
    """
    Search for users based on specified criteria.

    This function searches for users by first name, last name, email, or phone number.
    Additional filters can be applied based on created_by_id and role_id.

    Args:
        db (Session): The database session.
        search_user (user_schemas.SearchUsersInput): The input schema containing search criteria.
        skip (int, optional): Number of users to skip for pagination. Defaults to 0.
        limit (int, optional): Maximum number of users to return. Defaults to 10.

    Returns:
        List[UserModel]: A list of UserModel objects that match the search criteria.

    Raises:
        HTTPException: If an error occurs during the database query.
    """
    try:
        query = db.query(UserModel).filter(
            (UserModel.first_name.ilike(f"%{search_user.search}%"))
            | (UserModel.last_name.ilike(f"%{search_user.search}%"))
            | (UserModel.email.ilike(f"%{search_user.search}%"))
            | (UserModel.phone.ilike(f"%{search_user.search}%"))
        )

        if search_user.created_by_id:
            query = query.filter(UserModel.created_by_id == search_user.created_by_id)

        if search_user.role_id:
            query = query.join(user_roles).filter(
                user_roles.c.role_id == search_user.role_id
            )

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        users = query.all()
        return users
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

def update_user(db: Session, user_id: int, user: user_schemas.UserInput):
    """
    Update user information in the database.

    This function updates a user's first name, last name, email, and phone number.
    It also checks for existing users and roles.

    Args:
        db (Session): The database session.
        user_id (int): The ID of the user to be updated.
        user (user_schemas.UserInput): The input schema containing user data.

    Returns:
        UserModel: The updated UserModel object.

    Raises:
        HTTPException: If the user is not found, the email already exists, or the role is invalid.
    """
    try:
        if not db.query(UserModel).filter(UserModel.id == user_id).first():
            raise HTTPException(status_code=404, detail="User not found")
        if user_email_exists(db, user.email, exclude_id=user_id):
            raise HTTPException(status_code=400, detail="User email already exists.")
        roles = db.query(RoleModel).filter(RoleModel.id == user.role_id).all()
        if user.role_id and not roles:
            raise HTTPException(status_code=404, detail="No valid role found")

        db_user = db.query(UserModel).filter(UserModel.id == user_id).first()
        db_user.first_name = user.first_name
        db_user.last_name = user.last_name
        db_user.email = user.email
        db_user.phone = user.phone
        db_user.address = user.address
        db_user.currency_id = user.currency_id
        db_user.country_id = user.country_id
        db_user.address = user.address
        db.commit()
        db.refresh(db_user)

        if user.role_id:
            # Clear existing permissions and add new ones
            db_user.roles = []
            db_user.roles.extend(roles)
            db.commit()

        return db_user
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

def change_user_password(
    db: Session, user_id: int, user: user_schemas.UserPasswordInput
):
    """
    Change the user's password in the database.

    This function verifies the old password and updates it to a new one.

    Args:
        db (Session): The database session.
        user_id (int): The ID of the user whose password is to be changed.
        user (user_schemas.UserPasswordInput): The input schema containing password information.

    Returns:
        UserModel: The updated UserModel object.

    Raises:
        HTTPException: If the user is not found, or the old password is incorrect.
    """
    try:
        if not db.query(UserModel).filter(UserModel.id == user_id).first():
            raise HTTPException(status_code=404, detail="User not found")

        db_user = db.query(UserModel).filter(UserModel.id == user_id).first()

        # Verifying the password
        is_correct = verify_password(user.old_password, db_user.password)
        if not is_correct:
            raise HTTPException(status_code=404, detail="Password is incorrect")

        user_schemas.UserPasswordInput.validate(user)

        hashed_password = get_password_hash(user.new_password)
        db_user.password = hashed_password
        db.commit()
        db.refresh(db_user)
        return db_user
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

def delete_user(db: Session, user_id: int):
    """
    Delete a user from the database.

    This function checks if the user exists and if they are referenced in other records
    before deleting.

    Args:
        db (Session): The database session.
        user_id (int): The ID of the user to be deleted.

    Returns:
        bool: True if the user was deleted successfully.

    Raises:
        HTTPException: If the user is not found or is referenced in other records.
    """
    try:
        
        user = db.query(UserModel).filter_by(id=user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        

        # Check if the user is referenced in any other table
        is_referenced = (
            db.query(UserModel).filter(UserModel.created_by_id == user_id).first()
            or db.query(StudentModel)
            .filter(StudentModel.created_by_id == user_id)
            .first()
            or db.query(FiliereModel)
            .filter(FiliereModel.created_by_id == user_id)
            .first()
            or db.query(AccessConditionModel)
            .filter(AccessConditionModel.created_by_id == user_id)
            .first()
            or db.query(ActionHistoryModel)
            .filter(ActionHistoryModel.user_id == user_id)
            .first()
            or db.query(BillingInfoModel)
            .filter(BillingInfoModel.user_id == user_id)
            .first()
            or db.query(GalleryModel)
            .filter(GalleryModel.created_by_id == user_id)
            .first()
            or db.query(InterviewModel)
            .filter(InterviewModel.scheduled_by_id == user_id)
            .first()
            or db.query(UserNotificationModel)
            .filter(UserNotificationModel.user_id == user_id)
            .first()
            or db.query(NotificationModel)
            .filter(NotificationModel.sent_by_id == user_id)
            .first()
            or db.query(PaymentModel)
            .filter(PaymentModel.created_by_id == user_id)
            .first()
            or db.query(PaymentModel)
            .filter(PaymentModel.cancelled_by_id == user_id)
            .first()
             or db.query(RequestModel)
            .filter(RequestModel.created_by_id == user_id)
            .first()
             or db.query(RequestModel)
            .filter(RequestModel.validated_by_id == user_id)
            .first()
             or db.query(SchoolAdminRegistrationRequestModel)
            .filter(SchoolAdminRegistrationRequestModel.user_id == user_id)
            .first()
             or db.query(WebsiteImageModel)
            .filter(WebsiteImageModel.created_by_id == user_id)
            .first()
            or db.query(StudentEducationLevelModel)
            .filter(StudentEducationLevelModel.validated_by_id == user_id)
            .first()
            or db.query(StudentDocumentProvidedModel)
            .filter(StudentDocumentProvidedModel.validated_by_id == user_id)
            .first()
            or db.query(StudentFiliereModel)
            .filter(StudentFiliereModel.validated_by_id == user_id)
            .first()
            or db.query(StudentFiliereModel)
            .filter(StudentFiliereModel.updated_by_id == user_id)
            .first()
        )

        if is_referenced:
            raise HTTPException(
                status_code=400,
                detail="User is referenced in other records and cannot be deleted",
            )

        db.query(user_roles).filter(user_roles.c.user_id == user_id).delete()

        
        db.delete(user)
        db.commit()
        return True
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

def activate_user(db: Session, user_id: int):
    """
    Activate a user in the database.

    This function sets the user's is_active status to True.

    Args:
        db (Session): The database session.
        user_id (int): The ID of the user to be activated.

    Returns:
        UserModel: The updated UserModel object.

    Raises:
        HTTPException: If the user is not found.
    """
    try:
        if not db.query(UserModel).filter(UserModel.id == user_id).first():
            raise HTTPException(status_code=404, detail="User not found")
        db_user = db.query(UserModel).filter(UserModel.id == user_id).first()
        db_user.is_active = True
        db.commit()
        db.refresh(db_user)
        
        send_email(
            db_user.email,
            f"Activation account",
            f"Dear {db_user.first_name} {db_user.last_name},\n\nYour account is activated",
        )
        return db_user
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

def disactivate_user(db: Session, user_id: int):
    """
    Deactivate a user in the database.

    This function sets the user's is_active status to False.

    Args:
        db (Session): The database session.
        user_id (int): The ID of the user to be deactivated.

    Returns:
        UserModel: The updated UserModel object.

    Raises:
        HTTPException: If the user is not found.
    """
    try:
        if not db.query(UserModel).filter(UserModel.id == user_id).first():
            raise HTTPException(status_code=404, detail="User not found")
        db_user = db.query(UserModel).filter(UserModel.id == user_id).first()
        db_user.is_active = False
        db.commit()
        db.refresh(db_user)
        return db_user
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

def upload_profile(db: Session, user_id: int, file: UploadFile = File(...)):
    """
    Upload a user's profile picture.

    This function saves the uploaded file to disk and updates the user's profile path.

    Args:
        db (Session): The database session.
        user_id (int): The ID of the user whose profile is being updated.
        file (UploadFile): The uploaded file containing the profile picture.

    Returns:
        UserModel: The updated UserModel object.

    Raises:
        HTTPException: If the user is not found or if an error occurs during the upload.
    """
    try:
        user = db.query(UserModel).filter(UserModel.id == user_id).first()

        if not user:
            raise HTTPException(status_code=404, detail="No valid User found")

        # Step 1: Create the upload directory if it doesn't exist
        if not os.path.exists(settings.UPLOAD_DIRECTORY):
            os.makedirs(settings.UPLOAD_DIRECTORY)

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

            user.profile = unique_filename

        db.commit()
        db.refresh(user)

        return user
    except HTTPException as e:
        db.rollback()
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
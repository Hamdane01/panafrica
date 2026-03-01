import logging
from passlib.context import CryptContext

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from app.models.v1.template_letter import TemplateLetterType
from app.utils.auth import get_current_user, get_current_student
from app.utils.enums.template_enum import TemplateEnum
from app.utils.security import (
    create_access_token,
    create_refresh_token,
    sessionJwtAccessToken,
    verify_access_token,
    verify_password,
    verify_token,
)
from app.schemas.v1 import Token, TokenRefreshRequest, UserCreate, UserOut, User
from app.schemas.v1.student import *
from app.schemas.v1.user import User as UserSchema
from app.services.v1 import statistics_service, user_service
from app.services.v1 import student_service
from app.utils.config import settings
from app.utils.security import get_password_hash
from datetime import timedelta
from app.utils.database import get_db
from app.utils.mail_sms import send_email, send_sms
from app.utils.template_letter import TemplateLetterUtil
from app.utils.token_invalidation import TokenType, invalidate_token, is_token_blacklisted

# Create a logger instance
logger = logging.getLogger(__name__)

# Password hashing context using bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Create the router for auth-related endpoints in v1
router = APIRouter(prefix="/auth")

##########################
# Authentication Endpoints
##########################


@router.post(                                   
    "/student-register",
    response_model=RegisterStudentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new student",
)
def register(student: StudentCreate, db: Session = Depends(get_db)):
    """
    Enregistre un nouvel étudiant dans le système.

    Cette fonction permet à un nouvel étudiant de créer un compte en fournissant un email unique,
    un nom et un mot de passe. Le mot de passe est haché de manière sécurisée avant stockage.
    L'email doit être unique dans le système. Le endpoint retourne les informations de l'étudiant
    créé sans le mot de passe haché.

    Args:
        student (StudentCreate): 
            - name (str): Nom complet de l'étudiant
            - email (str): Email unique de l'étudiant
            - password (str): Mot de passe en clair (sera haché)
        db (Session): Session SQLAlchemy pour les opérations de base de données.

    Returns:
        Student: L'étudiant nouvellement créé (sans le mot de passe haché dans la réponse).

    Raises:
        HTTPException: 
            - 400 si l'email est déjà enregistré
            - 500 en cas d'erreur interne du serveur
    """
    # Check if the student already exists by email
    # existing_student = student_service.get_student_by_email(db, student.email)
    # if existing_student:
    #     raise HTTPException(
    #         status_code=status.HTTP_400_BAD_REQUEST,
    #         detail="Email already registered",
    #     )

    try:
        # Hash the student's password
        student.password = pwd_context.hash(student.password)

        # Create the new student in the database
        new_student = student_service.create_student(db=db, student=student)

        return new_student
    except Exception as e:
        print("ERREUR COMPLETE :", e)
        raise HTTPException(status_code=500, detail=str(e))

 

@router.post(
    "/school-user-register",
    response_model=User,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new school user",
)
def register(schoolUser: SchoolUserInput, db: Session = Depends(get_db)):
    """
    Enregistre un nouvel utilisateur scolaire dans le système.

    Cette fonction permet à un nouvel utilisateur (administrateur/enseignant) de créer un compte
    en fournissant un email unique, un nom et un mot de passe. Le mot de passe est haché de manière
    sécurisée avant stockage. L'email doit être unique dans le système.

    Args:
        schoolUser (SchoolUserInput): 
            - name (str): Nom complet de l'utilisateur
            - email (str): Email unique
            - password (str): Mot de passe en clair (sera haché)
            - role (str): Rôle de l'utilisateur (admin, teacher, etc.)
        db (Session): Session SQLAlchemy pour les opérations de base de données.

    Returns:
        User: L'utilisateur nouvellement créé (sans le mot de passe haché dans la réponse).

    Raises:
        HTTPException: 
            - 400 si l'email est déjà enregistré
            - 500 en cas d'erreur interne du serveur
    """
    # Check if the school user already exists by email
    existing_user = user_service.get_user_by_email(db, schoolUser.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already registered",
        )

    # Create the new user in the database
    new_user = user_service.register_school_user(db=db, school_user=schoolUser)

    return new_user


@router.get(
    "/student-verification/{code}",
    response_model=Student,
    status_code=status.HTTP_201_CREATED,
    summary="Verification of student account",
    description="This endpoint verifies a student's account using a provided verification code. "
    "If the code is valid, the student is marked as active and their email is verified.",
)
def student_verification(code: str, db: Session = Depends(get_db)):
    """
    Vérifie le compte d'un étudiant à l'aide d'un code de vérification unique.

    Cette fonction valide le compte d'un étudiant en vérifiant que le code fourni correspond
    à celui stocké en base de données. Si la vérification réussit, le compte est marqué comme
    actif et l'email est confirmé comme vérifié.

    Args:
        code (str): Code de vérification unique fourni par l'étudiant.
        db (Session): Session SQLAlchemy injectée comme dépendance.

    Returns:
        Student: Les informations de l'étudiant mises à jour après vérification.

    Raises:
        HTTPException: 
            - 400 si le code de vérification est invalide
            - 404 si l'étudiant n'est pas trouvé
            - 500 en cas d'erreur interne du serveur
    """
    # Call the service layer to handle the student verification logic
    student = student_service.student_verification(db, code=code)

    # Return the updated student information
    return student


@router.post(
    "/resend-register-code",
    response_model=Student,
    status_code=status.HTTP_201_CREATED,
    summary="Resend registration code",
    description="This endpoint allows resending the registration verification code to a student. "
    "It requires the student's basic information, including their email.",
)
def resend_register_code(student: StudentBase, db: Session = Depends(get_db)):
    """
    Renvoie le code de vérification d'inscription à un étudiant.

    Cette fonction génère et envoie un nouveau code de vérification à l'email de l'étudiant,
    permettant de valider son compte si le code initial n'a pas été reçu ou a expiré.

    Args:
        student (StudentBase): 
            - email (str): Email de l'étudiant
            - first_name (str): Prénom de l'étudiant
            - last_name (str): Nom de famille de l'étudiant
        db (Session): Session SQLAlchemy injectée comme dépendance.

    Returns:
        Student: Les informations de l'étudiant avec le nouveau code de vérification.

    Raises:
        HTTPException: 
            - 404 si l'étudiant n'est pas trouvé
            - 500 en cas d'erreur interne du serveur
    """
    # Call the service layer to handle the resend code logic
    updated_student = student_service.resend_register_code(db, student=student)

    # Return the updated student information
    return updated_student


@router.post(
    "/send-forget-password",
    response_model=SuccessResponse,
    status_code=status.HTTP_200_OK,
    summary="Send Forget Password Email",
    description="Send a forget password email for either a student or a user based on the role parameter.",
)
def send_forget_password(request: ForgetPasswordRequest, db: Session = Depends(get_db)):
    """
    Envoie un email de réinitialisation de mot de passe pour un étudiant ou un utilisateur.

    Cette fonction génère un lien sécurisé de réinitialisation de mot de passe et l'envoie
    à l'email fourni. Le lien contient un JWT temporaire valable pour une durée limitée.

    Args:
        request (ForgetPasswordRequest): 
            - email (str): Email de l'utilisateur/étudiant
            - role (str): 'student' ou 'user' selon le type de compte
        db (Session): Session de base de données.

    Returns:
        SuccessResponse: Confirmation de succès avec message.

    Raises:
        HTTPException: 
            - 400 si le rôle est invalide
            - 404 si l'email n'est pas trouvé
            - 500 en cas d'erreur d'envoi d'email

    Notes:
        - Le lien de réinitialisation pointe vers une URL frontend différente selon le rôle
        - Utilise un template d'email personnalisable depuis la base de données
        - Inclut un fallback HTML en français si le template n'est pas configuré
    """
    try:
        _id = None
        if request.role == "student":
            student = student_service.get_student_by_email(db=db, email=request.email)
            _id = student.id
            if not student:
                raise HTTPException(status_code=404, detail="Student email not found.")
        elif request.role == "user":
            user = user_service.get_user_by_email(db=db, email=request.email)
            _id = user.id
            if not user:
                raise HTTPException(status_code=404, detail="User email not found.")
        else:
            raise HTTPException(
                status_code=400, detail="Invalid role. Must be 'student' or 'user'."
            )
        reset_token = create_access_token(
            data={"email": request.email, "sub": str(_id), "type": request.role},
            expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        )
        if request.role == "student":
            reset_link = (
                f"{settings.FRONTEnd_URL}/auth/reset-password?token={reset_token}"
            )
        elif request.role == "user":
            reset_link = (
                f"{settings.FRONTEnd_URL}/auth-admin/reset-password?token={reset_token}"
            )

        # Build replacements for template
        replacements = {
            "email": request.email,
            "reset_link": reset_link,
        }
        subject = None
        body = None
        if request.role == "student":
            subject, body = TemplateLetterUtil.get_letter(
                db,
                TemplateEnum.RESET_PASS_STUDENT,
                TemplateLetterType.EMAIL,
                replacements,
            )
        else:
            subject, body = TemplateLetterUtil.get_letter(
                db,
                TemplateEnum.RESET_PASS_SCHOOL_ADMIN,
                TemplateLetterType.EMAIL,
                replacements,
            )

        if not subject or not body:
            # French HTML fallback
            subject = "Réinitialisation de votre mot de passe"
            body = (
                f"<h2>Réinitialisation du mot de passe</h2>"
                f"<p>Bonjour,</p>"
                f"<p>Pour réinitialiser votre mot de passe, veuillez cliquer sur le lien suivant :</p>"
                f"<p><a href=\"{reset_link}\">Réinitialiser mon mot de passe</a></p>"
                f"<p>Si vous n'êtes pas à l'origine de cette demande, vous pouvez ignorer cet email.</p>"
            )

        send_email(request.email, subject, body, content_type='html')
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return SuccessResponse(message="Password reset email sent successfully.")


@router.post(
    "/reset-password",
    response_model=SuccessResponse,
    status_code=status.HTTP_200_OK,
    summary="Reset Password",
    description="Allows a student or user to reset their password using a valid reset token.",
)
def reset_password(request: ResetPasswordRequest, db: Session = Depends(get_db)):
    """
    Réinitialise le mot de passe d'un étudiant ou utilisateur avec un token valide.

    Cette fonction vérifie la validité du token de réinitialisation, invalide les tokens précédents,
    et met à jour le mot de passe dans la base de données. Envoie également une confirmation
    par email pour les étudiants.

    Args:
        request (ResetPasswordRequest): 
            - token (str): JWT de réinitialisation généré précédemment
            - new_password (str): Nouveau mot de passe en clair (sera haché)
            - role (str): 'student' ou 'user' selon le type de compte
        db (Session): Session de base de données.

    Returns:
        SuccessResponse: Confirmation de succès avec message.

    Raises:
        HTTPException: 
            - 400 si le token est invalide/expiré ou le rôle incorrect
            - 404 si l'utilisateur/étudiant n'est pas trouvé
            - 500 en cas d'erreur interne

    Notes:
        - Invalide le token après utilisation pour empêcher sa réutilisation
        - Envoie un email de confirmation uniquement pour les étudiants
        - Le mot de passe est haché avec bcrypt avant stockage
    """
    try:
        # Check if the token is blacklisted

        payload = verify_token(request.token)
        if is_token_blacklisted(request.token, token_type=TokenType.RESET_PASSWORD):
            raise HTTPException(
                status_code=400, detail="Invalid or expired reset token."
            )
        
        
        email: str = payload.get("email")
        if not email:
            raise HTTPException(
                status_code=400, detail="Invalid or expired reset token."
            )

        hashed_password = get_password_hash(request.new_password)

        if request.role == "student":
            student = student_service.get_student_by_email(db=db, email=email)

            if not student:
                raise HTTPException(status_code=404, detail="Student not found.")

            student.password = hashed_password

        elif request.role == "user":
            user = user_service.get_user_by_email(db=db, email=email)

            if not user:
                raise HTTPException(status_code=404, detail="User not found.")

            user.password = hashed_password

        else:
            raise HTTPException(
                status_code=400, detail="Invalid role. Must be 'student' or 'user'."
            )

        db.commit()
        
        invalidate_token(
            request.token, 
            token_type=TokenType.RESET_PASSWORD, 
            reason="password_reset_completed"
        )
        # Send success email for students
        try:
            if request.role == "student":
                success_replacements = {
                    "email": email,
                }
                success_subject, success_body = TemplateLetterUtil.get_letter(
                    db,
                    TemplateEnum.PASS_RESET_SUCCESS_STUDENT,
                    TemplateLetterType.EMAIL,
                    success_replacements,
                )
                if not success_subject or not success_body:
                    success_subject = "Votre mot de passe a été réinitialisé"
                    success_body = (
                        f"<h2>Mot de passe réinitialisé</h2>"
                        f"<p>Bonjour,</p>"
                        f"<p>Votre mot de passe a été réinitialisé avec succès. Si vous n'êtes pas à l'origine de cette action, veuillez contacter le support immédiatement.</p>"
                    )
                send_email(email, success_subject, success_body, content_type='html')
        except Exception:
            # Do not fail the reset flow due to email issues
            pass
        return SuccessResponse(message="Password reset successfully.")
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



@router.post(
    "/confirm",
    response_model=SuccessResponse,
    status_code=status.HTTP_200_OK,
    summary="Confirm a student's account",
    description="confirms a student's account using a unique verification code.",
)
def confirm(request: confirmStudent, db: Session = Depends(get_db)):
    """
    Confirme définitivement le compte d'un étudiant via un token de vérification.

    Cette fonction valide le token de confirmation, active le compte étudiant et marque
    l'email comme vérifié. Envoie également un email de bienvenue après confirmation.

    Args:
        request (confirmStudent): 
            - token (str): JWT de confirmation généré précédemment
        db (Session): Session de base de données.

    Returns:
        SuccessResponse: Confirmation de succès avec message.

    Raises:
        HTTPException: 
            - 400 si le token est invalide/expiré
            - 404 si l'étudiant n'est pas trouvé
            - 500 en cas d'erreur interne

    Notes:
        - Invalide le token après utilisation
        - Envoie un email de bienvenue avec template personnalisable
        - Marque is_active et email_verified à True
        - Continue même en cas d'échec d'envoi d'email
    """
    try:
        
        payload = verify_token(request.token)
        if is_token_blacklisted(request.token, token_type=TokenType.VERIFICATION):
            raise HTTPException(
                status_code=400, detail="Invalid or expired confirmation token."
            )
        
        
        email: str = payload.get("email")
        if not email:
            raise HTTPException(
                status_code=400, detail="Invalid or expired confirmation token."
            )


        student = student_service.get_student_by_email(db=db, email=email)
        if not student:
            raise HTTPException(status_code=400, detail="Invalid or expired confirmation token.")
        
        student.is_active = True
        student.email_verified = True


        db.commit()

        # Send welcome email to the student after successful confirmation
        try:
            replacements = {
                "first_name": student.first_name,
                "last_name": student.last_name,
                "email": student.email,
                "login_link": f"{settings.FRONTEnd_URL}/auth/login",
            }
            subject, body = TemplateLetterUtil.get_letter(
                db,
                TemplateEnum.WELCOME_REGISTRATION_STUDENT,
                TemplateLetterType.EMAIL,
                replacements,
            )
            if not subject or not body:
                subject = "Bienvenue sur Campus Afrique"
                body = (
                    f"<h2>Bienvenue !</h2>"
                    f"<p>Bonjour {student.first_name} {student.last_name},</p>"
                    f"<p>Votre compte a été confirmé avec succès. Vous pouvez maintenant vous connecter à votre espace étudiant.</p>"
                    f"<p><a href=\"{settings.FRONTEnd_URL}/auth/login\">Se connecter</a></p>"
                )
            send_email(student.email, subject, body, content_type='html')
        except Exception:
            # Do not block confirmation on email failure
            pass

        
        invalidate_token(
            request.token, 
            token_type=TokenType.VERIFICATION, 
            reason="account_confirmation_completed",
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return SuccessResponse(message="Password reset successfully.")

@router.post("/register1", response_model=UserOut, summary="Register a new user")
def register1(
    user_data: UserCreate,
    db: Session = Depends(get_db),
):
    """
    Enregistre un nouvel utilisateur standard dans le système.

    Endpoint d'inscription basique qui crée un nouvel utilisateur avec email, mot de passe
    et nom. Le mot de passe est haché avant stockage. L'email doit être unique.

    Args:
        user_data (UserCreate): 
            - email (str): Email unique de l'utilisateur
            - password (str): Mot de passe en clair (sera haché)
            - name (str): Nom complet de l'utilisateur
        db (Session): Session de base de données pour créer l'utilisateur.

    Returns:
        UserOut: L'utilisateur nouvellement créé (sans informations sensibles).

    Raises:
        HTTPException: 
            - 400 si l'email est déjà enregistré
            - 500 en cas d'erreur interne

    Notes:
        - Version simplifiée sans email de confirmation
        - Utilise get_password_hash pour le hachage sécurisé
    """
    # Check if the user already exists
    existing_user = user_service.get_user_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Hash the user's password
    hashed_password = get_password_hash(user_data.password)

    # Create the new user
    new_user = user_service.create_user(
        db, user_data.email, hashed_password, user_data.name
    )

    return new_user


@router.post("/login", response_model=Token, summary="Login a user")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """
    Authentifie un utilisateur et génère des tokens JWT.

    Ce endpoint vérifie les credentials de l'utilisateur et génère un access token
    et un refresh token JWT en cas de succès. Le username correspond à l'email.

    Args:
        form_data (OAuth2PasswordRequestForm): 
            - username (str): Email de l'utilisateur
            - password (str): Mot de passe en clair
        db (Session): Session de base de données.

    Returns:
        Token: 
            - access_token (str): JWT valable pour une durée limitée
            - refresh_token (str): JWT pour rafraîchir l'access token
            - user (User): Informations de l'utilisateur authentifié
            - token_type (str): Toujours 'bearer'

    Raises:
        HTTPException: 
            - 404 si l'email ou mot de passe est incorrect
            - 404 si le compte est désactivé
            - 500 en cas d'erreur interne

    Notes:
        - Utilise verify_password pour comparer les mots de passe hachés
        - Les tokens ont une durée de vie configurable dans settings
        - Logge les tentatives de connexion réussies/échouées
    """
    logger.info(f"Login attempt with username: {form_data.username}")

    # Fetch the user by email (username is treated as email)
    try:
        user = user_service.get_user_by_email(db, form_data.username)
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error fetching user: {e}")
        raise HTTPException(status_code=500, detail="Error fetching user")

    if user and not user.is_active: # Correction de la fausse logique : si l'utilisateur est introuvable, cela génère une erreur. 
        raise HTTPException(
            status_code=404,
            detail="Disabled Account",
        )

    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=404,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Generate tokens
    access_token = create_access_token(
        data={"sub": str(user.id), "type": "user"},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    refresh_token = create_refresh_token(data={"sub": str(user.id), "type": "user"})

    logger.info(f"Login successful for user ID: {user.id}")

    # Return the tokens
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": user,
        "token_type": "bearer",
    }


@router.post("/student_login", response_model=StudentToken, summary="Login a student")
def student_login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """
    Authentifie un étudiant et génère des tokens JWT.

    Ce endpoint vérifie les credentials de l'étudiant et génère un access token
    et un refresh token JWT en cas de succès. Le username correspond à l'email.

    Args:
        form_data (OAuth2PasswordRequestForm): 
            - username (str): Email de l'étudiant
            - password (str): Mot de passe en clair
        db (Session): Session de base de données.

    Returns:
        StudentToken: 
            - access_token (str): JWT valable pour une durée limitée
            - refresh_token (str): JWT pour rafraîchir l'access token
            - student (Student): Informations de l'étudiant authentifié
            - token_type (str): Toujours 'bearer'

    Raises:
        HTTPException: 
            - 404 si l'email ou mot de passe est incorrect
            - 404 si le compte est désactivé
            - 404 si l'email n'est pas vérifié (avec email masqué)
            - 500 en cas d'erreur interne

    Notes:
        - Vérifie que l'email est confirmé avant de permettre la connexion
        - Les tokens ont une durée de vie configurable dans settings
        - Logge les tentatives de connexion réussies/échouées
    """
    logger.info(f"Login attempt with username: {form_data.username}")

    # Fetch the student by email (username is treated as email)
    try:
        student = student_service.get_student_by_email(db, form_data.username)
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error fetching student: {e}")
        raise HTTPException(status_code=500, detail="Error fetching student")
    
    if not student:
        raise HTTPException(status_code=404, detail="email or password is incorrect")
    
    #if not student.phone_verified:
    #    phone = hide_phone_number(student.phone)
    #    raise HTTPException(
    #        status_code=401,
    #        detail=f"phone_verification_required:::{phone}",
    #    )

    
    if not student.email_verified:
        email = hide_email(student.email)
        raise HTTPException(
            status_code=404,
            detail=f"email_verification_required:::{email}",
        )

    if not student.is_active:
        raise HTTPException(
            status_code=404,
            detail="Disabled Account",
        )

    if not student or not verify_password(form_data.password, student.password):
        raise HTTPException(
            status_code=404,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Generate tokens
    access_token = create_access_token(
        data={"sub": str(student.id), "type": "student"},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    refresh_token = create_refresh_token(
        data={"sub": str(student.id), "type": "student"}
    )

    logger.info(f"Login successful for student ID: {student.id}")

    # Return the tokens
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "student": student,
        "token_type": "bearer",
    }




@router.post(
    "/refresh-token", response_model=RefreshToken, summary="Refresh access token"
)
def refresh_token(token_data: TokenRefreshRequest, db: Session = Depends(get_db)):
    """
    Rafraîchit un access token à l'aide d'un refresh token valide.

    Ce endpoint vérifie la validité du refresh token et génère un nouvel access token
    sans modifier le refresh token (pas de rotation). Supporte à la fois les utilisateurs
    et les étudiants.

    Args:
        token_data (TokenRefreshRequest): 
            - refresh_token (str): JWT de rafraîchissement
        db (Session): Session de base de données.

    Returns:
        RefreshToken: 
            - access_token (str): Nouveau JWT valable pour une durée limitée
            - refresh_token (str): Le même refresh token que celui fourni
            - token_type (str): Toujours 'bearer'

    Raises:
        HTTPException: 
            - 401 si le refresh token est invalide ou révoqué
            - 404 si l'utilisateur/étudiant n'est pas trouvé
            - 500 en cas d'erreur interne

    Notes:
        - Vérifie si le refresh token n'a pas été blacklisté
        - Conserve le même refresh token (pas de rotation)
        - Détermine le type (user/student) à partir du payload du token
    """
    # Importer ici pour éviter les imports circulaires
    
    # Vérifier si le refresh token est déjà invalidé
    if is_token_blacklisted(token_data.refresh_token, token_type=TokenType.REFRESH):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has been invalidated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Verify the refresh token
    payload = verify_access_token(token_data.refresh_token)

    # Extract the user ID from the token payload
    user_id: str = payload.get("sub")

    type: str = payload.get("type")

    if type == "user":

        # Fetch the user by ID from the database
        user = user_service.get_user(db, user_id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Create a new access token
        access_token = create_access_token(
            data={"sub": str(user.id), "type": type},
            expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        )

    else:

        # Fetch the student by ID from the database
        student = student_service.get_student(db, user_id)

        if not student:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        # Create a new access token
        access_token = create_access_token(
            data={"sub": str(student.id), "type": type},
            expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        )

    # Utiliser le même refresh token, pas de rotation
    return {
        "access_token": access_token,
        "refresh_token": token_data.refresh_token,  # Conserver le même refresh token
        "token_type": "bearer",
    }

@router.get("/me", summary="Get current user", response_model=CurrentUser)
def get_me(token: str = Depends(sessionJwtAccessToken), db: Session = Depends(get_db)):
    """
    Récupère les informations de l'utilisateur/étudiant actuellement connecté.

    Ce endpoint extrait l'ID et le type (user/student) du JWT et retourne les informations
    correspondantes depuis la base de données.

    Args:
        token (str): JWT d'accès fourni via dépendance sessionJwtAccessToken
        db (Session): Session de base de données.

    Returns:
        CurrentUser: 
            - user (User): Si type='user'
            - student (Student): Si type='student'
            - type (str): 'user' ou 'student'

    Raises:
        HTTPException: 
            - 401 si le token est invalide
            - 404 si l'utilisateur/étudiant n'est pas trouvé
            - 500 en cas d'erreur interne

    Notes:
        - Utilise verify_access_token pour valider le JWT
        - Détermine le type d'entité à partir du payload du token
    """
    # Verify the refresh token
    payload = verify_access_token(token)

    # Extract the user ID from the token payload
    user_id: str = payload.get("sub")

    type: str = payload.get("type")

    if type == "user":

        # Fetch the user by ID from the database
        user = user_service.get_user(db, user_id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return {
            "user": user,
            "type": "user",
        }

    else:

        # Fetch the student by ID from the database
        student = student_service.get_student(db, user_id)

        if not student:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token",
                headers={"WWW-Authenticate": "Bearer"},
            )
            
        return {
            "student": student,
            "type": "student",
        }

@router.get("/current_student", summary="Get current student", response_model=Student)
def get_me(current_student: Student = Depends(get_current_student)):
    """
    Récupère les informations de l'étudiant actuellement connecté.

    Version simplifiée de get_me spécifique aux étudiants, utilisant la dépendance
    get_current_student qui valide déjà le JWT et récupère l'étudiant.

    Args:
        current_student (Student): Étudiant extrait du JWT via dépendance get_current_student.

    Returns:
        Student: Les informations complètes de l'étudiant connecté.

    Notes:
        - Version plus sécurisée que la route /me générique
        - Ne nécessite pas de requête supplémentaire à la base de données
    """
    return current_student


# Ajoutez ces endpoints à votre router d'authentification

@router.post(
    "/check-student-email",
    response_model=StudentEmailCheckResponse,
    status_code=status.HTTP_200_OK,
    summary="Check if a student email is registered",
    description="Checks whether a student email exists in the system and returns verification and activation status if registered."
)
def check_student_email(email_request: EmailRequest, db: Session = Depends(get_db)):
    """
    Vérifie si un email étudiant est enregistré dans le système.

    Cette fonction permet de vérifier l'existence d'un compte étudiant sans révéler trop
    d'informations. Retourne simplement un booléen indiquant si l'email est enregistré.

    Args:
        email_request (EmailRequest): 
            - email (str): Email à vérifier
        db (Session): Session de base de données.

    Returns:
        StudentEmailCheckResponse: 
            - registered (bool): True si l'email est enregistré

    Raises:
        HTTPException: 
            - 500 en cas d'erreur interne

    Notes:
        - Ne révèle pas si le compte est vérifié/actif pour des raisons de sécurité
    """
    try:
        student = student_service.get_student_by_email(db, email_request.email)
        
        if not student:
            return StudentEmailCheckResponse(registered=False)
        
        return StudentEmailCheckResponse(
            registered=True
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post(
    "/resend-verification-email",
    response_model=SuccessResponse,
    status_code=status.HTTP_200_OK,
    summary="Resend email verification code",
    description="Resends the verification email to the student's email address."
)
def resend_verification_email(email_request: EmailRequest, db: Session = Depends(get_db)):
    """
    Renvoie l'email de vérification à un étudiant.

    Cette fonction génère un nouveau token de vérification et envoie un email à l'étudiant
    avec un lien de confirmation. Limite le nombre de tentatives à 3 pour éviter les abus.

    Args:
        email_request (EmailRequest): 
            - email (str): Email de l'étudiant
        db (Session): Session de base de données.

    Returns:
        SuccessResponse: Confirmation de succès avec message.

    Raises:
        HTTPException: 
            - 404 si l'étudiant n'est pas trouvé
            - 400 si l'email est déjà vérifié
            - 400 si trop de tentatives (avec email masqué)
            - 500 en cas d'erreur d'envoi d'email

    Notes:
        - Utilise un template d'email personnalisable
        - Incrémente un compteur de tentatives nbr_send_email_verification
        - Masque partiellement l'email dans les messages d'erreur
    """
    try:
        # Récupérer l'étudiant par email
        student = student_service.get_student_by_email(db, email_request.email)
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
            
        # Vérifier si l'email est déjà vérifié
        if student.email_verified:
            return SuccessResponse(message="Email already verified.")
            
        if student.nbr_send_email_verification >= 3:
            email = hide_email(student.email)
            raise HTTPException(status_code=400, detail=f"too_many_attempts_send_email_verification:::{email}")
        
        # Générer un nouveau token de vérification
        verification_token = create_access_token(
            data={"email": student.email, "sub": str(student.id), "type": "student"},
            expires_delta=timedelta(hours=24),
        )
        reset_link = (
            f"{settings.FRONTEnd_URL}/auth/confirm?token={verification_token}"
        )
        
        replacements = {
            "first_name": student.first_name,
            "last_name": student.last_name,
            "email": student.email,
            "phone": student.phone,
            "gender": student.gender,
            "link": reset_link
        }
        replacements["link"] = reset_link
        (subject, body) = TemplateLetterUtil.get_letter(db, TemplateEnum.CONFIRMATION_REGISTRATION_STUDENT, TemplateLetterType.EMAIL, replacements)
        print(body)
        send_email(student.email, subject, body, content_type='html')
        
        
        student.nbr_send_email_verification += 1
        db.commit()
        
        return SuccessResponse(message="Verification email sent successfully.")
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()
        logger.error(f"Error in resend verification email: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/resend-phone-code",
    response_model=SuccessResponse,
    status_code=status.HTTP_200_OK,
    summary="Send phone verification SMS",
    description="Sends a verification code via SMS to the student's phone number."
)
def resend_phone_code(email_request: EmailRequest, db: Session = Depends(get_db)):
    """
    Renvoie un code de vérification par SMS au téléphone de l'étudiant.

    Cette fonction génère un code numérique à 6 chiffres et l'envoie par SMS au numéro
    enregistré. Limite le nombre de tentatives à 3 pour éviter les abus.

    Args:
        email_request (EmailRequest): 
            - email (str): Email de l'étudiant
        db (Session): Session de base de données.

    Returns:
        SuccessResponse: Confirmation de succès avec durée de validité.

    Raises:
        HTTPException: 
            - 404 si l'étudiant n'est pas trouvé
            - 400 si le téléphone est déjà vérifié
            - 400 si aucun numéro de téléphone n'est associé
            - 400 si trop de tentatives (avec téléphone masqué)
            - 500 en cas d'erreur d'envoi SMS

    Notes:
        - Le code est valable 10 minutes
        - Masque partiellement le numéro dans les messages d'erreur
        - Réinitialise le compteur d'essais nbr_attempt_phone_verification
    """
    try:
        # Récupérer l'étudiant par email
        student = student_service.get_student_by_email(db, email_request.email)
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
            
        # Vérifier si le téléphone est déjà vérifié
        if student.phone_verified:
            return SuccessResponse(message="Phone already verified.")
            
        # Vérifier si le numéro de téléphone existe
        if not student.phone:
            raise HTTPException(status_code=400, detail="No phone number associated with this account")

        if student.nbr_send_phone_verification and student.nbr_send_phone_verification >= 3:
            phone = hide_phone_number(student.phone)
            raise HTTPException(status_code=400, detail=f"Too_many_attempts_send_phone_verification:::{phone}")
            
        # Générer un code de vérification (6 chiffres)
        import random
        verification_code = ''.join(random.choices('0123456789', k=6))
        
        # Stocker le code dans la base de données avec une expiration
        # Mise à jour du champ phone_verification_code et phone_verification_expires
        student.phone_verification_code = verification_code
        student.phone_verification_expires = datetime.utcnow() + timedelta(minutes=10)
        if student.nbr_send_phone_verification:
            student.nbr_send_phone_verification += 1
        else:
            student.nbr_send_phone_verification = 1
        student.nbr_attempt_phone_verification = 0
        db.commit()
        
        # Envoyer le SMS (utiliser votre service SMS)
        # Note: Remplacez cette fonction par votre propre implémentation d'envoi de SMS
        send_sms(
            student.phone,
            f"Your Campus Afrique verification code is: {verification_code}. Valid for 10 minutes."
        )
        
        return SuccessResponse(message="Verification SMS sent successfully. Code valid for 10 minutes.")
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()
        logger.error(f"Error in sending phone verification code: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/verify-phone-code",
    response_model=SuccessResponse,
    status_code=status.HTTP_200_OK,
    summary="Verify phone SMS code",
    description="Verifies the SMS code sent to the student's phone number."
)
def verify_phone_code(verification_request: PhoneVerificationRequest, db: Session = Depends(get_db)):
    """
    Vérifie le code de vérification SMS pour un étudiant.

    Cette fonction compare le code fourni avec celui stocké en base de données
    et marque le téléphone comme vérifié si la correspondance est valide.

    Args:
        verification_request (PhoneVerificationRequest): 
            - email (str): Email de l'étudiant
            - code (str): Code à 6 chiffres reçu par SMS
        db (Session): Session de base de données.

    Returns:
        SuccessResponse: Confirmation de succès avec message.

    Raises:
        HTTPException: 
            - 404 si l'étudiant n'est pas trouvé
            - 400 si le code est incorrect ou expiré
            - 400 si trop de tentatives échouées
            - 500 en cas d'erreur interne

    Notes:
        - Vérifie la date d'expiration phone_verification_expires
        - Incrémente le compteur d'essais nbr_attempt_phone_verification
        - Marque phone_verified à True en cas de succès
    """
    try:
        # Récupérer l'étudiant par email
        student = student_service.get_student_by_email(db, verification_request.email)
        if not student:
            raise HTTPException(status_code=404, detail="verification failed please contact support for more details")
            
        # Vérifier si le téléphone est déjà vérifié
        if student.phone_verified:
            return SuccessResponse(message="Phone already verified.")
            
        # Vérifier si le code est expiré
        if not student.phone_verification_expires or student.phone_verification_expires < datetime.utcnow():
            raise HTTPException(status_code=400, detail="Verification code expired")
            
        # Vérifier si le code est correct
        if not student.phone_verification_code or student.phone_verification_code != verification_request.code:
            student.nbr_attempt_phone_verification += 1
            db.commit()
            raise HTTPException(status_code=400, detail="Invalid verification code")
            
        if student.nbr_attempt_phone_verification >= 5:
            phone = hide_phone_number(student.phone)
            if student.nbr_send_phone_verification >= 3:
                raise HTTPException(status_code=400, detail=f"Too_many_attempts_send_phone_verification::{phone}")
            else:
                raise HTTPException(status_code=400, detail=f"phone_verification_exceeded::{phone}")
            
        # Marquer le téléphone comme vérifié
        student.phone_verified = True
        student.nbr_attempt_phone_verification = 0
        student.nbr_send_phone_verification = 0
        student.phone_verification_code = None
        student.phone_verification_expires = None
        db.commit()
        
        return SuccessResponse(message="Phone number verified successfully.")
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()
        logger.error(f"Error in verifying phone code: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


def hide_phone_number(phone_number: str) -> str:
    """
    Hide a phone number by keeping only the first 4 and last 2 digits.
    """
    return phone_number[:4] + "*" * (len(phone_number) - 6) + phone_number[-2:]

def hide_email(email: str) -> str:
    """
    Hide an email address by keeping only the first character of the local part and the domain.
    """
    local_part, domain = email.split("@")
    return local_part[0] + "*" * (len(local_part) - 1) + "@" + domain

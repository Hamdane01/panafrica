# =============================================================================
# Importations standard et tierces
# =============================================================================
from typing import Optional, List, Dict, Any, Union
import logging

# =============================================================================
# Importations SQLAlchemy et FastAPI
# =============================================================================
from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException, status
from pydantic import EmailStr

# =============================================================================
# Importations internes - Modèles, schémas et utilitaires
# =============================================================================
from app.models.v1.permissions_category import PermissionsCategoryEnum
from app.models.v1.user import User as UserModel
from app.models.v1.role import Role as RoleModel
from app.models.v1.user_role import *
from app.models.v1.role_permission import *
from app.models.v1.school_admin_registration import (
    SchoolAdminRegistrationRequest as SchoolAdminRegistrationRequestModel,
    StatusRequest
)

from app.schemas.v1.school_admin_registration import (
    SchoolAdminRegistrationRequestCreate,
    SchoolAdminRegistrationRequestUpdate,
    SchoolAdminRegistrationRequestOut,
    SchoolAdminRegistrationRequestList
)

from app.utils.helpers import user_email_exists
from app.utils.security import generate_password, get_password_hash
from app.utils.mail_sms import send_email
from app.utils.config import settings
from app.utils.template_letter import TemplateLetterUtil
from app.utils.enums.template_enum import TemplateEnum
from app.models.v1.template_letter import TemplateLetterType

# =============================================================================
# Configuration du Logger
# =============================================================================
logger = logging.getLogger(__name__)

# =============================================================================
# Classe de Service pour la Gestion des Demandes d'Inscription d'Administrateur Scolaire
# =============================================================================
class SchoolAdminRegistrationRequestService:
    """
    Service pour gérer les demandes d'inscription d'administrateur scolaire.
    Ce service encapsule toute la logique métier associée.
    """

    # -------------------------------------------------------------------------
    # Méthode d'envoi de notification par email
    # -------------------------------------------------------------------------
    @staticmethod
    def send_email_notification(db: Session, request: SchoolAdminRegistrationRequestModel) -> bool:
        """
        Envoie une notification par email selon le statut de la demande.

        Args:
            request: La demande d'inscription concernée.

        Returns:
            bool: True si l'email a été envoyé avec succès, False sinon.
        """
        try:
            # Préparer les remplacements pour le template
            replacements = {
                "first_name": request.first_name,
                "last_name": request.last_name,
                "email": request.email,
                "phone": request.phone,
                "school_name": request.school.name if getattr(request, 'school', None) and getattr(request.school, 'name', None) else "",
                
            }

            subject = None
            body = None

            if request.status == StatusRequest.new:
                # Confirmation de réception de la demande (utilise le template)
                subject, body = TemplateLetterUtil.get_letter(
                    db,
                    TemplateEnum.REQUEST_CREATED_SCHOOL_ADMIN,
                    TemplateLetterType.EMAIL,
                    replacements,
                )

                if not subject or not body:
                    # Fallback spécifique pour la confirmation de réception (FR)
                    subject = "Demande d'inscription reçue"
                    body = f"""
                    <h2>Demande d'inscription reçue</h2>
                    <p>Bonjour {request.first_name} {request.last_name},</p>
                    <p>Nous avons bien reçu votre demande d'inscription en tant qu'administrateur{(" de l'école " + replacements['school_name']) if replacements.get('school_name') else ''}.</p>
                    <p>Notre équipe va examiner votre demande et vous reviendra dans les plus brefs délais.</p>
                    """
            else:
                # Mise à jour de statut (accepted / declined)
                subject_templates = {
                    StatusRequest.accepted: "Votre demande d'inscription a été acceptée",
                    StatusRequest.declined: "Votre demande d'inscription a été refusée",
                }
                subject = subject_templates.get(request.status, "Mise à jour de votre demande d'inscription")

                # Fallback HTML pour la mise à jour de statut
                content = f"""
                <h2>Mise à jour de votre demande d'inscription</h2>
                <p>Bonjour {request.first_name} {request.last_name},</p>
                <p>Votre demande d'inscription en tant qu'administrateur a été mise à jour.</p>
                <p>Statut actuel : <strong>{request.status.value if hasattr(request.status, 'value') else request.status}</strong></p>
                """
                if request.status == StatusRequest.accepted:
                    content += """
                    <p>Félicitations ! Vous pouvez désormais accéder à la plateforme en tant qu'administrateur.</p>
                    <p>Vous recevrez prochainement un email avec vos identifiants de connexion.</p>
                    """
                elif request.status == StatusRequest.declined:
                    content += """
                    <p>Nous regrettons de vous informer que votre demande n'a pas été acceptée.</p>
                    <p>Pour plus d'informations, n'hésitez pas à nous contacter.</p>
                    """
                body = content

            # Envoi de l'email (HTML)
            send_email(
                email=request.email,
                subject=subject,
                body=body,
                content_type='html'
            )
            return True
        except HTTPException as e:
            raise e
        except Exception as e:
            logger.error(f"Error sending the email: {str(e)}")
            return False

    # -------------------------------------------------------------------------
    # Création d'une nouvelle demande d'inscription
    # -------------------------------------------------------------------------
    @staticmethod
    def create(db: Session, request_data: SchoolAdminRegistrationRequestCreate) -> SchoolAdminRegistrationRequestOut:
        """
        Crée une nouvelle demande d'inscription d'administrateur scolaire.

        Args:
            db: Session de la base de données.
            request_data: Données de la demande à créer.

        Returns:
            La demande créée.

        Raises:
            HTTPException: En cas d'erreur pendant la création.
        """
        try:
            # Vérifier si l'email existe déjà
            if user_email_exists(db, request_data.email):
                raise HTTPException(status_code=400, detail="User email already exists.")
            
            # Vérifier si l'email existe déjà
            existing_request = db.query(SchoolAdminRegistrationRequestModel).filter(
                SchoolAdminRegistrationRequestModel.email == request_data.email,
                SchoolAdminRegistrationRequestModel.status.in_([StatusRequest.accepted, StatusRequest.new]) # fix notin_ to _in
            ).first()

            if existing_request:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="An administrator with this email has already made a request"
                )

            # Création de la demande
            db_request = SchoolAdminRegistrationRequestModel(
                **request_data.dict(exclude_unset=True)
            )
            db.add(db_request)
            db.commit()
            db.refresh(db_request)

            # Envoi de notification par email
            SchoolAdminRegistrationRequestService.send_email_notification(db, db_request)
            return db_request

        except HTTPException as e:
            db.rollback()
            logger.error(f"HTTP error during status update: {str(e)}")
            raise e
        except Exception as e:
            db.rollback()
            logger.error(f"Unexpected error during status update: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"An unexpected error occurred: {str(e)}"
            )

    # -------------------------------------------------------------------------
    # Récupération d'une demande par son ID
    # -------------------------------------------------------------------------
    @staticmethod
    def get_by_id(db: Session, request_id: int) -> SchoolAdminRegistrationRequestOut:
        """
        Récupère une demande d'inscription via son ID.

        Args:
            db: Session de la base de données.
            request_id: ID de la demande.

        Returns:
            La demande correspondante.

        Raises:
            HTTPException: Si la demande n'est pas trouvée.
        """
        db_request = db.query(SchoolAdminRegistrationRequestModel).filter(
            SchoolAdminRegistrationRequestModel.id == request_id
        ).first()

        if not db_request:
            logger.warning(f"Request not found: ID={request_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Registration request not found"
            )
        return db_request

    # -------------------------------------------------------------------------
    # Récupération d'une demande par email
    # -------------------------------------------------------------------------
    @staticmethod
    def get_by_email(db: Session, email: EmailStr) -> SchoolAdminRegistrationRequestOut:
        """
        Récupère une demande d'inscription via l'email.

        Args:
            db: Session de la base de données.
            email: L'email à rechercher.

        Returns:
            La demande correspondante.

        Raises:
            HTTPException: Si la demande n'est pas trouvée.
        """
        db_request = db.query(SchoolAdminRegistrationRequestModel).filter(
            SchoolAdminRegistrationRequestModel.email == email
        ).first()

        if not db_request:
            logger.warning(f"Request not found for email: {email}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No registration request found for this email"
            )
        return db_request

    # -------------------------------------------------------------------------
    # Récupération de toutes les demandes avec filtrage et pagination
    # -------------------------------------------------------------------------
    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        status_filter: Optional[StatusRequest] = None,
        country_id: Optional[int] = None,
        school_id: Optional[int] = None,
        search: Optional[str] = None,
        sort_by: str = "created_at",
        sort_desc: bool = True
    ) -> SchoolAdminRegistrationRequestList:
        """
        Récupère l'ensemble des demandes avec possibilité de filtrage et pagination.

        Args:
            db: Session de la base de données.
            skip: Nombre d'éléments à sauter (pour la pagination).
            limit: Nombre maximal d'éléments à retourner.
            status_filter: Filtre par statut.
            country_id: Filtre par pays.
            school_id: Filtre par école.
            search: Recherche sur les noms et emails.
            sort_by: Champ pour le tri.
            sort_desc: Tri descendant si True, ascendant sinon.

        Returns:
            Une liste paginée des demandes.
        """
        query = db.query(SchoolAdminRegistrationRequestModel).options(
            joinedload(SchoolAdminRegistrationRequestModel.user),
            joinedload(SchoolAdminRegistrationRequestModel.school),
            joinedload(SchoolAdminRegistrationRequestModel.country)
        )

        # Filtrage par statut
        valid_status_filter = None
        if status_filter:
            try:
                valid_status = StatusRequest(status_filter)
                valid_status_filter = valid_status
            except ValueError:
                valid_status_filter = None

        if valid_status_filter:
            query = query.filter(SchoolAdminRegistrationRequestModel.status == valid_status_filter)

        # Filtrage par pays et école
        if country_id:
            query = query.filter(SchoolAdminRegistrationRequestModel.country_id == country_id)
        if school_id:
            query = query.filter(SchoolAdminRegistrationRequestModel.school_id == school_id)

        # Filtre de recherche sur le nom et l'email
        if search and len(search) >= 2:
            search_term = f"%{search}%"
            query = query.filter(
                (SchoolAdminRegistrationRequestModel.first_name.ilike(search_term)) |
                (SchoolAdminRegistrationRequestModel.last_name.ilike(search_term)) |
                (SchoolAdminRegistrationRequestModel.email.ilike(search_term))
            )

        # Tri
        try:
            sort_column = getattr(SchoolAdminRegistrationRequestModel, sort_by, None)
            if sort_column is not None:
                query = query.order_by(sort_column.desc() if sort_desc else sort_column.asc())
            else:
                query = query.order_by(
                    SchoolAdminRegistrationRequestModel.created_at.desc() if sort_desc
                    else SchoolAdminRegistrationRequestModel.created_at.asc()
                )
        except (AttributeError, TypeError):
            query = query.order_by(SchoolAdminRegistrationRequestModel.created_at.desc())

        # Pagination et validation des éléments
        total = query.count()
        items_query = query.offset(skip).limit(limit)
        all_items = items_query.all()
        valid_items = [item for item in all_items if item.school is not None]
        print("valid_items : ", valid_items)

        return SchoolAdminRegistrationRequestList(
            items=valid_items,
            total=total,
            page=(skip // limit) + 1 if limit > 0 else 1,
            size=limit,
            pages=(total // limit) + (1 if total % limit > 0 else 0)
        )

    # -------------------------------------------------------------------------
    # Mise à jour d'une demande d'inscription
    # -------------------------------------------------------------------------
    @staticmethod
    def update(
        db: Session,
        request_id: int,
        request_data: SchoolAdminRegistrationRequestUpdate
    ) -> SchoolAdminRegistrationRequestOut:
        """
        Met à jour une demande d'inscription existante.

        Args:
            db: Session de la base de données.
            request_id: ID de la demande à mettre à jour.
            request_data: Données de mise à jour (mise à jour partielle possible).

        Returns:
            La demande mise à jour.

        Raises:
            HTTPException: En cas d'erreur lors de la mise à jour.
        """
        db_request = SchoolAdminRegistrationRequestService.get_by_id(db, request_id)

        try:
            if db_request.status == StatusRequest.accepted:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="The request has already been accepted and cannot be modified."
                )
            if db_request.status == StatusRequest.declined:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="The request has already been declined and cannot be modified."
                )
                
            
            update_data = request_data.dict(exclude_unset=True, exclude_none=True)

            # Vérifier la modification de l'email
            if "email" in update_data and update_data["email"] != db_request.email:
                existing = db.query(SchoolAdminRegistrationRequestModel).filter(
                    SchoolAdminRegistrationRequestModel.email == update_data["email"],
                    SchoolAdminRegistrationRequestModel.id != request_id
                ).first()
                if existing:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="This email address is already used by another request"
                    )

            for key, value in update_data.items():
                setattr(db_request, key, value)

            db.commit()
            db.refresh(db_request)
            logger.info(f"Request updated: ID={db_request.id}, Modified fields: {list(update_data.keys())}")
            return db_request

        except HTTPException as e:
            db.rollback()
            logger.error(f"HTTP error during status update: {str(e)}")
            raise e
        except Exception as e:
            db.rollback()
            logger.error(f"Unexpected error during status update: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"An unexpected error occurred: {str(e)}"
            )

    # -------------------------------------------------------------------------
    # Suppression d'une demande d'inscription
    # -------------------------------------------------------------------------
    @staticmethod
    def delete(db: Session, request_id: int) -> Dict[str, bool]:
        """
        Supprime une demande d'inscription d'administrateur scolaire.

        Args:
            db: Session de la base de données.
            request_id: ID de la demande à supprimer.

        Returns:
            Dictionnaire indiquant le succès de l'opération.

        Raises:
            HTTPException: En cas d'erreur lors de la suppression.
        """
        db_request = SchoolAdminRegistrationRequestService.get_by_id(db, request_id)

        try:
            if db_request.status == StatusRequest.accepted:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="The request has already been accepted and cannot be deleted."
                )
            
            db.delete(db_request)
            db.commit()
            logger.info(f"Request deleted: ID={request_id}")
            return {"success": True}

        except HTTPException as e:
            db.rollback()
            logger.error(f"HTTP error during status update: {str(e)}")
            raise e
        except Exception as e:
            db.rollback()
            logger.error(f"Unexpected error during status update: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"An unexpected error occurred: {str(e)}"
            )


    # -------------------------------------------------------------------------
    # Mise à jour du statut d'une demande et création d'utilisateur associé
    # -------------------------------------------------------------------------
    @staticmethod
    def update_status(
        db: Session,
        request_id: int,
        new_status: StatusRequest,
        current_user: UserModel,
        send_notification: bool = False
    ) -> SchoolAdminRegistrationRequestOut:
        """
        Met à jour le statut d'une demande d'inscription et, si le nouveau statut est "accepted",
        crée un utilisateur scolaire, assigne les rôles et permissions, et envoie un email avec les
        identifiants.

        Args:
            db: Session de la base de données.
            request_id: ID de la demande.
            new_status: Nouveau statut à appliquer.
            current_user: Utilisateur authentifié qui effectue l'opération.
            send_notification: Si True, envoie une notification par email.

        Returns:
            La demande mise à jour.

        Raises:
            HTTPException: En cas d'erreur.
        """
        db_request = SchoolAdminRegistrationRequestService.get_by_id(db, request_id)

        if db_request.status == new_status:
            return db_request
        
        if db_request.status == StatusRequest.accepted:
            raise HTTPException(
                status_code=400,
                detail="Status update not permitted since the request has already been accepted."
            )
        try:
            db_request.status = new_status

            if new_status == StatusRequest.accepted:
                # Récupération de la demande
                school_admin_request = db.query(SchoolAdminRegistrationRequestModel).filter(
                    SchoolAdminRegistrationRequestModel.id == request_id
                ).first()

                if not school_admin_request:
                    logger.warning(f"No registration request found with ID {request_id}")
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Registration request not found"
                    )
                
                if user_email_exists(db, school_admin_request.email):
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST, 
                        detail="User email already exists."
                    )
                
                # Récupérer le rôle "school"
                roles = db.query(RoleModel).filter(RoleModel.category_permission_id == PermissionsCategoryEnum.SCHOOL_ADMIN ).all()
                if not roles:
                    raise HTTPException(status_code=404, detail="No valid school role found")
                
                # Génération et hash du mot de passe
                password = generate_password()
                hashed_password = get_password_hash(password)

                # Création d'une instance d'utilisateur
                db_user = UserModel(
                    first_name=school_admin_request.first_name,
                    last_name=school_admin_request.last_name,
                    email=school_admin_request.email,
                    phone=school_admin_request.phone,
                    address="",  # Adresse par défaut vide
                    country_id=school_admin_request.country_id,
                    password=hashed_password,
                    created_by_id=current_user.id,
                    is_active=True,
                    school_id=school_admin_request.school_id
                )
                db.add(db_user)
                db.flush()

                # Attribution des rôles à l'utilisateur
                db_user.roles = []
                db_user.roles.extend(roles)
                db.flush()
                
                # Lier l'utilisateur créé à la demande
                db_request.user_id = db_user.id

                # Préparer et envoyer l'email de notification des identifiants via template avec fallback FR
                cred_replacements = {
                    "first_name": db_user.first_name,
                    "last_name": db_user.last_name,
                    "email": db_user.email,
                    "phone": db_user.phone,
                    "account_link": f"{settings.FRONTEnd_URL}/auth-admin/login",
                    "password": password,
                }

                subject, body = TemplateLetterUtil.get_letter(
                    db,
                    TemplateEnum.ACCOUNT_ACCESS_SCHOOL_ADMIN,
                    TemplateLetterType.EMAIL,
                    cred_replacements,
                )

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

                send_email(db_user.email, subject, body, content_type='html')

                # Send welcome email to school admin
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
                            f"<p>Votre compte administrateur a été activé avec succès. Vous pouvez vous connecter à votre espace d'administration.</p>"
                            f"<p><a href=\"{settings.FRONTEnd_URL}/auth-admin/login\">Se connecter</a></p>"
                        )
                    send_email(db_user.email, welcome_subject, welcome_body, content_type='html')
                except Exception:
                    pass
                  
            db.commit()
            db.refresh(db_request)

            if send_notification:
                email_sent = SchoolAdminRegistrationRequestService.send_email_notification(db, db_request)
                if not email_sent:
                    logger.warning(f"Notification email could not be sent for request ID={request_id}")

            logger.info(f"Status updated: ID={request_id}, New status={new_status}")
            return db_request

        except HTTPException as e:
            db.rollback()
            logger.error(f"HTTP error during status update: {str(e)}")
            raise e
        except Exception as e:
            db.rollback()
            logger.error(f"Unexpected error during status update: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"An unexpected error occurred: {str(e)}"
            )

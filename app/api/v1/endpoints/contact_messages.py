from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.decorators.v1.permissions import require_permissions
from app.services.v1 import contact_message_service
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.schemas.v1 import contact_message as contact_message_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/contact_messages")


@router.post("/", response_model=contact_message_schemas.ContactMessage)
def create_contact_message(
    contact_message: contact_message_schemas.ContactMessageInput,
    db: Session = Depends(get_db),
):
    """
    Crée un nouveau message de contact.
    
    Cette fonction permet aux utilisateurs d'envoyer des messages de contact via l'API.
    Les messages peuvent contenir des demandes d'information, des feedbacks ou autres requêtes.
    
    Args:
        contact_message (ContactMessageInput): Objet contenant les détails du message.
            - name (str): Nom de l'expéditeur
            - email (str): Email de contact
            - phone (str, optional): Numéro de téléphone
            - object (str): Sujet du message
            - message (str): Contenu détaillé
        db (Session): Session de base de données SQLAlchemy.
    
    Returns:
        ContactMessage: Le message créé avec ses métadonnées (ID, date de création, etc.)
    
    Raises:
        HTTPException:
            - 400 si les données sont invalides ou incomplètes
            - 500 en cas d'erreur serveur lors de la création
    """
    return contact_message_service.create_contact_message(
        db=db, contact_message=contact_message
    )


@router.get("/", response_model=list[contact_message_schemas.ContactMessage])
@require_permissions([PermissionEnum.READ_CONTACT_MESSAGE])
def read_contact_messages(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupère la liste des messages de contact avec pagination optionnelle.
    
    Cette fonction permet aux administrateurs de consulter l'historique des messages reçus.
    Nécessite la permission READ_CONTACT_MESSAGE.
    
    Args:
        skip (int, optional): Nombre d'enregistrements à sauter (pagination).
        limit (int, optional): Nombre maximum d'enregistrements à retourner (pagination).
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur authentifié extrait du token JWT.
    
    Returns:
        List[ContactMessage]: Liste des messages de contact avec leurs métadonnées.
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions requises
    """
    contact_messages = contact_message_service.get_contact_messages(
        db, skip=skip, limit=limit
    )
    return contact_messages


@router.get(
    "/{contact_message_id}", response_model=contact_message_schemas.ContactMessage
)
@require_permissions([PermissionEnum.READ_CONTACT_MESSAGE])
def read_contact_message(
    contact_message_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupère un message de contact spécifique par son ID.
    
    Cette fonction permet de consulter un message particulier.
    Nécessite la permission READ_CONTACT_MESSAGE.
    
    Args:
        contact_message_id (int): ID du message à récupérer.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur authentifié extrait du token JWT.
    
    Returns:
        ContactMessage: Le message correspondant à l'ID fourni.
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions requises
            - 404 si le message n'existe pas
    """
    return contact_message_service.get_contact_message(
        db, contact_message_id=contact_message_id
    )


@router.delete("/{contact_message_id}")
@require_permissions([PermissionEnum.DELETE_CONTACT_MESSAGE])
def delete_contact_message(
    contact_message_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Supprime un message de contact par son ID.
    
    Cette fonction permet aux administrateurs de supprimer définitivement un message.
    Nécessite la permission DELETE_CONTACT_MESSAGE.
    
    Args:
        contact_message_id (int): ID du message à supprimer.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur authentifié extrait du token JWT.
    
    Returns:
        dict: Confirmation de la suppression avec le status_code 204.
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions requises
            - 404 si le message n'existe pas
    """
    return contact_message_service.delete_contact_message(
        db=db, contact_message_id=contact_message_id
    )

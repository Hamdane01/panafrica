from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.decorators.v1.permissions import require_permissions
from app.services.v1 import session_service
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.schemas.v1 import session as session_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/sessions")


@router.post("/", response_model=session_schemas.Session)
@require_permissions([PermissionEnum.CREATE_SESSION])
def create_session(
    session: session_schemas.SessionInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Créer une nouvelle session.
    
    Cette fonction permet d'enregistrer une nouvelle session en base de données.
    Une session représente une période d'activité du système (ex: année scolaire).
    
    Args:
        session (SessionInput): Données de la session à créer.
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        Session: L'objet Session créé avec ses métadonnées.
    
    Raises:
        HTTPException:
            - 400: Si les données fournies sont invalides
            - 401: Si l'utilisateur n'est pas authentifié
            - 403: Si l'utilisateur n'a pas la permission CREATE_SESSION
    """
    return session_service.create_session(db=db, session=session)


@router.get("/{session_id}", response_model=session_schemas.Session)
@require_permissions([PermissionEnum.READ_SESSION])
def read_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupérer une session spécifique par son ID.
    
    Cette fonction permet de consulter les détails d'une session existante
    en base de données en utilisant son identifiant unique.
    
    Args:
        session_id (int): Identifiant unique de la session à récupérer.
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        Session: L'objet Session correspondant à l'ID demandé.
    
    Raises:
        HTTPException:
            - 404: Si aucune session ne correspond à l'ID fourni
            - 401: Si l'utilisateur n'est pas authentifié
            - 403: Si l'utilisateur n'a pas la permission READ_SESSION
    """
    db_session = session_service.get_session(db, session_id=session_id)
    if not db_session:
        raise HTTPException(status_code=404, detail="Session not found")
    return db_session


@router.get("/", response_model=List[session_schemas.Session])
# @require_permissions([
#   PermissionEnum.READ_SESSION,
#   PermissionEnum.READ_SETTING_SA
#   ], _or=True)
def read_sessions(
    search: Optional[str] = '',
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupérer la liste des sessions avec pagination optionnelle.
    
    Cette fonction permet de lister toutes les sessions enregistrées
    avec possibilité de filtrage et de pagination.
    
    Args:
        search (str, optional): Terme de recherche pour filtrer les sessions.
        skip (int, optional): Nombre d'enregistrements à sauter (pagination).
        limit (int, optional): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        List[Session]: Liste des objets Session correspondant aux critères.
    
    Raises:
        HTTPException:
            - 401: Si l'utilisateur n'est pas authentifié
            - 403: Si l'utilisateur n'a pas les permissions requises
    """
    sessions = session_service.get_sessions(db, search=search, skip=skip, limit=limit)
    return sessions


@router.put("/{session_id}", response_model=session_schemas.Session)
@require_permissions([PermissionEnum.UPDATE_SESSION])
def update_session(
    session_id: int,
    session: session_schemas.SessionInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Mettre à jour une session existante.
    
    Cette fonction permet de modifier les métadonnées d'une session
    existante en base de données.
    
    Args:
        session_id (int): Identifiant unique de la session à modifier.
        session (SessionInput): Nouvelles données pour la session.
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        Session: L'objet Session mis à jour avec ses nouvelles métadonnées.
    
    Raises:
        HTTPException:
            - 400: Si les données fournies sont invalides
            - 401: Si l'utilisateur n'est pas authentifié
            - 403: Si l'utilisateur n'a pas la permission UPDATE_SESSION
            - 404: Si aucune session ne correspond à l'ID fourni
    """
    return session_service.update_session(db=db, session_id=session_id, session=session)


@router.delete("/{session_id}")
@require_permissions([PermissionEnum.DELETE_SESSION])
def delete_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Supprimer une session par son ID.
    
    Cette fonction permet de supprimer définitivement une session
    de la base de données en utilisant son identifiant unique.
    
    Args:
        session_id (int): Identifiant unique de la session à supprimer.
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        dict: Message confirmant la suppression.
    
    Raises:
        HTTPException:
            - 401: Si l'utilisateur n'est pas authentifié
            - 403: Si l'utilisateur n'a pas la permission DELETE_SESSION
            - 404: Si aucune session ne correspond à l'ID fourni
    """
    return session_service.delete_session(db=db, session_id=session_id)

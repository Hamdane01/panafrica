from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.decorators.v1.permissions import require_permissions
from app.services.v1 import filiere_service
from app.utils.database import get_db
from app.schemas.v1 import filiere as filiere_schemas
from app.schemas.v1 import user as user_schemas
from app.schemas.v1 import filiere_school_site_session as filiere_school_site_session_schemas
from app.schemas.v1 import filiere_school_site_access_condition as filiere_school_site_access_condition_schemas
from app.utils.auth import get_current_user
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/filieres")


@router.post("/", response_model=filiere_schemas.Filiere)
@require_permissions([PermissionEnum.CREATE_FILIERE])
def create_filiere(
    filiere: filiere_schemas.FiliereInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Crée une nouvelle filière académique.
    
    Cette fonction permet aux administrateurs d'ajouter des filières
    (formations, spécialités) dans le système. Nécessite CREATE_FILIERE.
    
    Args:
        filiere (FiliereInput): Données contenant :
            - name (str): Nom complet de la filière
            - code (str): Code unique
            - training_type (str): Type de formation
            - formation_duration (int): Durée en mois
            - domain_id (int): ID du domaine associé
            - school_site_ids (List[int]): IDs des écoles/sites
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        Filiere: La filière créée avec son ID.
    
    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Domaine ou site introuvable
    """
    return filiere_service.create_filiere(db=db, filiere=filiere, current_user=current_user)


@router.get("/", response_model=list[filiere_schemas.Filiere])
def read_filieres(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
):
    """
    Récupère la liste des filières avec pagination optionnelle.
    
    Retourne toutes les filières enregistrées dans le système.
    Accessible sans authentification pour consultation publique.
    
    Args:
        skip (int, optional): Nombre d'enregistrements à sauter.
        limit (int, optional): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy.
    
    Returns:
        List[Filiere]: Liste paginée des filières.
    """
    filieres = filiere_service.get_filieres(db, skip=skip, limit=limit)
    return filieres


@router.get("/assigned_school_sites", response_model=list[filiere_schemas.Filiere])
def read_filieres_assigned_school_sites(
    search: Optional[str] = "",
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupère les filières assignées à des écoles/sites.
    
    Permet de lister les filières actuellement associées à des établissements.
    
    Args:
        search (str, optional): Terme de recherche pour filtrer.
        skip (int, optional): Pagination - nombre à sauter.
        limit (int, optional): Pagination - nombre maximum à retourner.
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        List[Filiere]: Liste des filières avec leurs associations.
    """
    filieres = filiere_service.get_filieres_assigned_school_sites(
        db, search=search, skip=skip, limit=limit, current_user=current_user
    )
    return filieres


@router.get("/search", response_model=list[filiere_schemas.Filiere])
@require_permissions([PermissionEnum.READ_FILIERE])
def search_filieres(
    search_filiere: filiere_schemas.SearchFilieresInput,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Recherche des filières selon des critères spécifiques.
    
    Permet de filtrer les filières par domaine, niveau, type, etc.
    Nécessite la permission READ_FILIERE.
    
    Args:
        search_filiere (SearchFilieresInput): Critères contenant :
            - domain_id (int, optional): ID du domaine
            - training_level_id (int, optional): ID du niveau
            - training_type (str, optional): Type de formation
        skip (int, optional): Pagination - nombre à sauter.
        limit (int, optional): Pagination - nombre maximum à retourner.
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        List[Filiere]: Liste des filières correspondant aux critères.
    
    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
    """
    return filiere_service.search_filieres(db, search_filiere=search_filiere, skip=skip, limit=limit, current_user=current_user)


@router.get("/{filiere_id}", response_model=filiere_schemas.Filiere)
def read_filiere(
    filiere_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupère une filière spécifique par son ID.
    
    Donne accès aux détails complets d'une filière particulière.
    Accessible sans authentification pour consultation publique.
    
    Args:
        filiere_id (int): ID unique de la filière.
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié (optionnel).
    
    Returns:
        Filiere: La filière demandée avec toutes ses métadonnées.
    
    Raises:
        HTTPException:
            - 404: Filière introuvable
    """
    return filiere_service.get_filiere(db, filiere_id=filiere_id, current_user=current_user)


@router.put("/{filiere_id}", response_model=filiere_schemas.Filiere)
@require_permissions([PermissionEnum.UPDATE_FILIERE])
def update_filiere(
    filiere_id: int,
    filiere: filiere_schemas.FiliereInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Met à jour une filière existante.
    
    Permet de modifier les informations d'une filière (nom, code, durée, etc.).
    Nécessite la permission UPDATE_FILIERE.
    
    Args:
        filiere_id (int): ID de la filière à modifier.
        filiere (FiliereInput): Nouvelles données contenant :
            - name (str, optional): Nouveau nom
            - code (str, optional): Nouveau code
            - training_type (str, optional): Nouveau type
            - formation_duration (int, optional): Nouvelle durée
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        Filiere: La filière mise à jour.
    
    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Filière introuvable
    """
    return filiere_service.update_filiere(
        db=db, filiere_id=filiere_id, filiere=filiere, current_user=current_user
    )


@router.delete("/{filiere_id}")
@require_permissions([PermissionEnum.DELETE_FILIERE])
def delete_filiere(
    filiere_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Supprime définitivement une filière du système.
    
    Cette action est irréversible. Nécessite la permission DELETE_FILIERE.
    
    Args:
        filiere_id (int): ID de la filière à supprimer.
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        dict: Confirmation avec status_code 204.
    
    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Filière introuvable
            - 409: Si des formations ou étudiants sont liés
    """
    return filiere_service.delete_filiere(
        db=db, filiere_id=filiere_id, current_user=current_user
    )

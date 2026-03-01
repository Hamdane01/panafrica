from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.decorators.v1.permissions import require_permissions
from app.services.v1 import filiere_school_site_session_service
from app.utils.database import get_db
from app.schemas.v1 import user as user_schemas
from app.schemas.v1 import filiere_school_site_session as filiere_school_site_session_schemas
from app.schemas.v1 import filiere_school_site_access_condition as filiere_school_site_access_condition_schemas
from app.utils.auth import get_current_user
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/filiere_school_sites")


@router.post("/search", response_model=list[filiere_school_site_session_schemas.FiliereSchoolSiteSession])
@require_permissions([PermissionEnum.READ_FILIERE_SCHOOL_SITE, PermissionEnum.READ_FILIERE_SCHOOL_SITE_SA], _or=True)
def search_filieres(
    search_filiere_school_site: filiere_school_site_session_schemas.SearchFiliereSchoolSitesInput,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Recherche des sessions filière/école/site selon des critères spécifiques.
    
    Permet de trouver des combinaisons filière-école-site en fonction de divers filtres.
    Nécessite soit READ_FILIERE_SCHOOL_SITE soit READ_FILIERE_SCHOOL_SITE_SA.
    
    Args:
        search_filiere_school_site (SearchFiliereSchoolSitesInput): Critères contenant :
            - filiere_id (int, optional): ID de la filière
            - school_site_id (int, optional): ID de l'école/site
            - active (bool, optional): Statut d'activation
        skip (int, optional): Pagination - nombre à sauter.
        limit (int, optional): Pagination - nombre maximum à retourner.
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        List[FiliereSchoolSiteSession]: Liste des sessions correspondantes.
    
    Raises:
        HTTPException:
            - 400: Critères invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
    """
    filieres = filiere_school_site_session_service.search_filiere_school_sites(
        db,
        search_filiere_school_site=search_filiere_school_site,
        skip=skip,
        limit=limit,
        current_user=current_user,
    )
    return filieres


@router.post("/search/all", response_model=list[filiere_school_site_session_schemas.FiliereSchoolSiteSession])
def search_all_filieres(
    search_filiere_school_site: filiere_school_site_session_schemas.SearchFiliereSchoolSitesInput,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db)
):
    """
    Recherche toutes les sessions filière/école/site (sans authentification).
    
    Version publique de la recherche, retourne toutes les combinaisons actives
    sans restriction de permissions.
    
    Args:
        search_filiere_school_site (SearchFiliereSchoolSitesInput): Critères contenant :
            - filiere_id (int, optional): ID de la filière
            - school_site_id (int, optional): ID de l'école/site
            - active (bool, optional): Statut d'activation
        skip (int, optional): Pagination - nombre à sauter.
        limit (int, optional): Pagination - nombre maximum à retourner.
        db (Session): Session SQLAlchemy.
    
    Returns:
        List[FiliereSchoolSiteSession]: Liste des sessions actives correspondantes.
    
    Raises:
        HTTPException:
            - 400: Critères invalides
    """
    filieres = filiere_school_site_session_service.search_all_filiere_school_sites(
        db,
        search_filiere_school_site=search_filiere_school_site,
        skip=skip,
        limit=limit,
    )
    return filieres


@router.post("/assign_to_school_sites", response_model=filiere_school_site_session_schemas.Filiere)
@require_permissions([PermissionEnum.ASSIGNMENT_FILIERE_TO_SCHOOL_SITES_SA])
def assign_filiere_to_school_sites(
    filiere_school_site_session: filiere_school_site_session_schemas.FiliereSchoolSiteSessionInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Assigne une filière à des écoles/sites spécifiques.
    
    Crée ou met à jour les associations entre une filière et des établissements.
    Nécessite la permission ASSIGNMENT_FILIERE_TO_SCHOOL_SITES_SA.
    
    Args:
        filiere_school_site_session (FiliereSchoolSiteSessionInput): Données contenant :
            - filiere_id (int): ID de la filière
            - school_site_ids (List[int]): IDs des écoles/sites
            - start_date (date): Date de début
            - end_date (date, optional): Date de fin
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        Filiere: La filière avec ses nouvelles associations.
    
    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Filière ou site introuvable
    """
    return filiere_school_site_session_service.assign_filiere_to_school_sites(
        db=db,
        filiere_school_site_session=filiere_school_site_session,
        current_user=current_user,
    )


@router.post(
    "/assign_filiere_school_sites_to_access_conditions",
    response_model=filiere_school_site_session_schemas.Filiere,
)
@require_permissions([PermissionEnum.ASSIGNMENT_FILIERE_SCHOOL_SITES_TO_ACCESS_CONDITIONS_SA])
def assign_filiere_school_sites_to_access_conditions(
    filiere_school_site_access_condition: filiere_school_site_access_condition_schemas.FiliereSchoolSiteAccessConditionInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Associe des conditions d'accès à des combinaisons filière/école/site.
    
    Permet de définir les critères d'éligibilité spécifiques pour chaque association.
    Nécessite la permission ASSIGNMENT_FILIERE_SCHOOL_SITES_TO_ACCESS_CONDITIONS_SA.
    
    Args:
        filiere_school_site_access_condition (FiliereSchoolSiteAccessConditionInput):
            Données contenant :
            - filiere_school_site_session_id (int): ID de l'association
            - access_condition_ids (List[int]): IDs des conditions d'accès
            - is_required (bool): Si les conditions sont obligatoires
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        Filiere: La filière avec ses nouvelles conditions d'accès.
    
    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Association ou condition introuvable
    """
    return filiere_school_site_session_service.assign_filiere_school_sites_to_access_conditions(
        db=db,
        filiere_school_site_access_condition=filiere_school_site_access_condition,
        current_user=current_user,
    )


@router.post("/update_filiere_school", response_model=filiere_school_site_session_schemas.FiliereSchoolSiteSession)
@require_permissions([PermissionEnum.UPDATE_FILIERE_SCHOOL_SITE_SA])
def update_filiere_school_site(
    filiere_school_site_session: filiere_school_site_session_schemas.FiliereSchoolSiteSessionUpdate,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Met à jour une association filière/école/site.
    
    Permet de modifier les paramètres d'une combinaison existante
    (dates, statut, etc.). Nécessite la permission UPDATE_FILIERE_SCHOOL_SITE_SA.
    
    Args:
        filiere_school_site_session (FiliereSchoolSiteSessionUpdate): Données contenant :
            - id (int): ID de l'association
            - start_date (date, optional): Nouvelle date de début
            - end_date (date, optional): Nouvelle date de fin
            - is_active (bool, optional): Nouveau statut d'activation
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        FiliereSchoolSiteSession: L'association mise à jour.
    
    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Association introuvable
    """
    return filiere_school_site_session_service.update_filiere_school_site(
        db=db,
        filiere_school_site_session=filiere_school_site_session,
        current_user=current_user,
    )


@router.delete(
    "/{filiere_school_site_session_id}",
    response_model=filiere_school_site_session_schemas.Filiere,
)
@require_permissions([PermissionEnum.DELETE_FILIERE_SCHOOL_SITE_SA])
def delete_filiere_school_site(
    filiere_school_site_session_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Supprime définitivement une association filière/école/site.
    
    Cette action est irréversible et supprime toutes les références.
    Nécessite la permission DELETE_FILIERE_SCHOOL_SITE_SA.
    
    Args:
        filiere_school_site_session_id (int): ID de l'association à supprimer.
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        Filiere: La filière concernée après suppression.
    
    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Association introuvable
            - 409: Si des candidatures existent pour cette association
    """
    return filiere_school_site_session_service.delete_filiere_school_site_session(
        db=db,
        filiere_school_site_session_id=filiere_school_site_session_id,
        current_user=current_user,
    )


@router.post("/import_filiere_school_sites", response_model=list[filiere_school_site_session_schemas.Filiere])
@require_permissions([PermissionEnum.IMPORT_FILIERE_SCHOOL_SITES_SA, PermissionEnum.IMPORT_FILIERE_SCHOOL_SITES], _or=True)
def import_filiere_school_sites(
    with_access_controls: bool,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Importe les associations filière/école/site pour la session actuelle.
    
    Permet de dupliquer les configurations d'une session à une autre.
    Nécessite soit IMPORT_FILIERE_SCHOOL_SITES_SA soit IMPORT_FILIERE_SCHOOL_SITES.
    
    Args:
        with_access_controls (bool): Si vrai, importe aussi les contrôles d'accès.
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        List[Filiere]: Liste des filières avec leurs nouvelles associations.
    
    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
    """
    return filiere_school_site_session_service.import_filiere_school_sites(
        db=db,
        with_access_controls=with_access_controls,
        current_user=current_user,
    )

@router.post("/activate/{filiere_school_site_session_id}", response_model=filiere_school_site_session_schemas.Filiere)
@require_permissions([PermissionEnum.UPDATE_FILIERE_SCHOOL_SITE_SA], _or=True)
def activate_filiere_school_site(
    filiere_school_site_session_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Active une association filière/école/site.
    
    Rend disponible une combinaison pour les candidatures.
    Nécessite la permission UPDATE_FILIERE_SCHOOL_SITE_SA.
    
    Args:
        filiere_school_site_session_id (int): ID de l'association
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        Filiere: La filière avec l'association activée.
    
    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Association introuvable
    """
    return filiere_school_site_session_service.activate_filiere_school_site_session(
        db=db,
        filiere_school_site_session_id=filiere_school_site_session_id,
    )
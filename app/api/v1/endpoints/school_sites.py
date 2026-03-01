from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.decorators.v1.permissions import require_permissions
from app.services.v1 import school_site_service
from app.utils.database import get_db
from app.schemas.v1 import school_site as school_site_schemas
from app.schemas.v1 import user as user_schemas
from app.schemas.v1 import school_site_training_level as school_site_training_level_schemas
from app.utils.auth import get_current_user
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/school_sites")


@router.post("/", response_model=school_site_schemas.SchoolSite)
@require_permissions([PermissionEnum.CREATE_SCHOOL_SITE_SA])
def create_school_site(
    school_site: school_site_schemas.SchoolSiteInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Créer un nouveau site scolaire.

    Cette fonction permet d'enregistrer un établissement scolaire dans le système.
    Seuls les utilisateurs avec les permissions CREATE_SCHOOL_SITE_SA peuvent effectuer cette action.

    Args:
        school_site (SchoolSiteInput): 
            Données du site scolaire contenant :
            - name (str): Nom de l'établissement
            - email (str): Email de contact
            - phone (str): Numéro de téléphone
            - type (str): Type d'établissement
            - website (Optional[str]): Site web
            - country_id (int): ID du pays
            - city_id (int): ID de la ville
            - address (str): Adresse physique
            - user_id (int): ID de l'administrateur responsable
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant la création.

    Returns:
        SchoolSite: Objet représentant le site scolaire créé.

    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 409 si le site existe déjà
    """
    return school_site_service.create_school_site(db=db, school_site=school_site, current_user=current_user)


@router.get("/", response_model=List[school_site_schemas.SchoolSite])
@require_permissions([
  PermissionEnum.READ_SCHOOL_SITES_SA, 
  PermissionEnum.READ_SCHOOL_SITES, 
  PermissionEnum.READ_STUDENT_CERTIFICATE, 
  PermissionEnum.READ_STUDENT_CERTIFICATE_SA
], _or=True)
def read_school_sites(
    search :Optional[str]='',
    school_id:Optional[int]=None,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Lister les sites scolaires avec recherche et pagination.

    Retourne une liste paginée de tous les établissements scolaires,
    avec possibilité de filtrage par recherche textuelle ou ID d'école.
    Accessible avec l'une des permissions requises.

    Args:
        search (Optional[str]): Terme de recherche (nom, email, etc.).
        school_id (Optional[int]): ID spécifique d'une école.
        skip (Optional[int]): Offset de pagination.
        limit (Optional[int]): Limite de résultats par page.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant la requête.

    Returns:
        List[SchoolSite]: Liste paginée des sites scolaires.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si aucune permission valide
    """
    school_sites = school_site_service.get_school_sites(
        db, search=search, skip=skip, limit=limit, current_user=current_user, school_id=school_id
    )
    return school_sites


@router.get("/all", response_model=List[school_site_schemas.SchoolSite])
def get_school_sites(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
):
    """
    Récupérer la liste publique des sites scolaires.

    Version non authentifiée permettant d'obtenir une liste paginée
    de tous les établissements scolaires enregistrés.

    Args:
        skip (Optional[int]): Offset de pagination.
        limit (Optional[int]): Limite de résultats par page.
        db (Session): Session de base de données SQLAlchemy.

    Returns:
        List[SchoolSite]: Liste des sites scolaires.

    Raises:
        HTTPException:
            - 500 en cas d'erreur serveur
    """
    school_sites = school_site_service.get_school_sites(db, skip=skip, limit=limit)
    return school_sites


@router.get("/active_school_sites", response_model=List[school_site_schemas.SchoolSite])
@require_permissions([PermissionEnum.READ_SCHOOL_SITES_SA, PermissionEnum.READ_SCHOOL_SITES], _or=True)
def read_active_school_sites(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Lister les sites scolaires actifs.

    Retourne uniquement les établissements marqués comme actifs dans le système.
    Nécessite l'une des permissions READ_SCHOOL_SITES_SA ou READ_SCHOOL_SITES.

    Args:
        skip (Optional[int]): Offset de pagination.
        limit (Optional[int]): Limite de résultats par page.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant la requête.

    Returns:
        List[SchoolSite]: Liste des sites actifs.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    school_sites = school_site_service.get_active_school_sites(
        db, skip=skip, limit=limit, current_user=current_user
    )
    return school_sites


@router.get("/disable_school_sites", response_model=List[school_site_schemas.SchoolSite])
@require_permissions([PermissionEnum.READ_SCHOOL_SITES_SA, PermissionEnum.READ_SCHOOL_SITES], _or=True)
def read_disable_school_sites(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Lister les sites scolaires désactivés.

    Retourne uniquement les établissements marqués comme désactivés dans le système.
    Nécessite l'une des permissions READ_SCHOOL_SITES_SA ou READ_SCHOOL_SITES.

    Args:
        skip (Optional[int]): Offset de pagination.
        limit (Optional[int]): Limite de résultats par page.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant la requête.

    Returns:
        List[SchoolSite]: Liste des sites désactivés.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    school_sites = school_site_service.get_disable_school_sites(
        db, skip=skip, limit=limit, current_user=current_user
    )
    return school_sites


@router.get("/school_sites_has_filieres", response_model=List[school_site_schemas.SchoolSite])
@require_permissions([PermissionEnum.READ_SCHOOL_SITES_SA, PermissionEnum.READ_SCHOOL_SITES], _or=True)
def read_school_sites_has_filieres(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupérer les sites scolaires ayant des filières actives.

    Retourne une liste paginée des établissements qui proposent
    au moins une filière de formation active.

    Args:
        skip (Optional[int]): Offset de pagination.
        limit (Optional[int]): Limite de résultats par page.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant la requête.

    Returns:
        List[SchoolSite]: Liste des sites avec filières.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    school_sites = school_site_service.get_school_sites_has_filieres(
        db, skip=skip, limit=limit, current_user=current_user
    )
    return school_sites


@router.post("/search", response_model=List[school_site_schemas.SchoolSite])
@require_permissions([PermissionEnum.READ_SCHOOL_SITES_SA, PermissionEnum.READ_SCHOOL_SITES], _or=True)
def search_school_sites(
    search_school_site: school_site_schemas.SearchSchoolSitesInput,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Rechercher des sites scolaires.

    Permet de filtrer les établissements scolaires en fonction de critères spécifiques.

    Args:
        search_school_site (SearchSchoolSitesInput): Critères de recherche.
        skip (Optional[int]): Offset de pagination.
        limit (Optional[int]): Limite de résultats par page.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant la requête.

    Returns:
        List[SchoolSite]: Liste des sites scolaires correspondant aux critères.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    school_sites = school_site_service.search_school_sites(
        db,
        search_school_site=search_school_site,
        skip=skip,
        limit=limit,
        current_user=current_user,
    )
    return school_sites


@router.post("/search/all", response_model=List[school_site_schemas.SchoolSite])
def search_school_sites_all(
    search_school_site: school_site_schemas.SearchSchoolSitesInput,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
):
    """
    Rechercher des sites scolaires (version publique).

    Version non authentifiée permettant de filtrer les établissements scolaires.

    Args:
        search_school_site (SearchSchoolSitesInput): Critères de recherche.
        skip (Optional[int]): Offset de pagination.
        limit (Optional[int]): Limite de résultats par page.
        db (Session): Session de base de données SQLAlchemy.

    Returns:
        List[SchoolSite]: Liste des sites scolaires correspondant aux critères.

    Raises:
        HTTPException:
            - 500 en cas d'erreur serveur
    """
    school_sites = school_site_service.search_school_sites(
        db, search_school_site=search_school_site, skip=skip, limit=limit
    )
    return school_sites


@router.get("/{school_site_id}", response_model=school_site_schemas.SchoolSite)
def read_school_site(
    school_site_id: int,
    db: Session = Depends(get_db)
):
    """
    Récupérer un site scolaire par son ID.

    Retourne les informations détaillées d'un établissement scolaire spécifique.

    Args:
        school_site_id (int): ID du site scolaire.
        db (Session): Session de base de données SQLAlchemy.

    Returns:
        SchoolSite: Objet représentant le site scolaire.

    Raises:
        HTTPException:
            - 404 si le site n'existe pas
    """
    return school_site_service.get_school_site(db, school_site_id=school_site_id)


@router.put("/{school_site_id}", response_model=school_site_schemas.SchoolSite)
@require_permissions([PermissionEnum.UPDATE_SCHOOL_SITE_SA, PermissionEnum.UPDATE_SCHOOL_SITE], _or=True)
def update_school_site(
    school_site_id: int,
    school_site: school_site_schemas.SchoolSiteInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Mettre à jour un site scolaire.

    Permet de modifier les informations d'un établissement scolaire existant.

    Args:
        school_site_id (int): ID du site scolaire à mettre à jour.
        school_site (SchoolSiteInput): Nouvelles informations du site scolaire.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant la mise à jour.

    Returns:
        SchoolSite: Objet représentant le site scolaire mis à jour.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si le site n'existe pas
    """
    return school_site_service.update_school_site(
        db=db, school_site_id=school_site_id, school_site=school_site, current_user=current_user
    )


@router.delete("/{school_site_id}")
@require_permissions([PermissionEnum.DELETE_SCHOOL_SITE_SA, PermissionEnum.DELETE_SCHOOL_SITE], _or=True)
def delete_school_site(
    school_site_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Supprimer un site scolaire.

    Permet de supprimer définitivement un établissement scolaire.

    Args:
        school_site_id (int): ID du site scolaire à supprimer.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant la suppression.

    Returns:
        dict: Confirmation de suppression.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si le site n'existe pas
    """
    return school_site_service.delete_school_site(db=db, school_site_id=school_site_id)


@router.get("/activate/{school_site_id}", response_model=school_site_schemas.SchoolSite)
@require_permissions([PermissionEnum.UPDATE_SCHOOL_SITE, PermissionEnum.UPDATE_SCHOOL_SITE_SA], _or=True)
def activate_school_site(
    school_site_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Activer un site scolaire.

    Permet de marquer un établissement scolaire comme actif.

    Args:
        school_site_id (int): ID du site scolaire à activer.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant l'activation.

    Returns:
        SchoolSite: Objet représentant le site scolaire activé.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si le site n'existe pas
    """
    return school_site_service.activate_school_site(db=db, school_site_id=school_site_id)


@router.get("/disactivate/{school_site_id}", response_model=school_site_schemas.SchoolSite)
@require_permissions([PermissionEnum.UPDATE_SCHOOL_SITE, PermissionEnum.UPDATE_SCHOOL_SITE_SA], _or=True)
def disactivate_school_site(
    school_site_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Désactiver un site scolaire.

    Permet de marquer un établissement scolaire comme désactivé.

    Args:
        school_site_id (int): ID du site scolaire à désactiver.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant la désactivation.

    Returns:
        SchoolSite: Objet représentant le site scolaire désactivé.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si le site n'existe pas
    """
    return school_site_service.disactivate_school_site(db=db, school_site_id=school_site_id)


@router.post("/assign_school_site_training_levels", response_model=school_site_schemas.SchoolSite)
@require_permissions([PermissionEnum.ASSIGN_SCHOOL_SITE_TRAINING_LEVELS])
def assign_school_site_training_levels(
    school_site_training_levels_input: school_site_training_level_schemas.SchoolSiteTrainingLevelInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Assigner des niveaux de formation à un site scolaire.

    Permet d'associer des niveaux de formation à un établissement scolaire.

    Args:
        school_site_training_levels_input (SchoolSiteTrainingLevelInput): Données d'assignation.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant l'assignation.

    Returns:
        SchoolSite: Objet représentant le site scolaire mis à jour.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    return school_site_service.assign_school_site_training_levels(
        db=db, school_site_training_levels_input=school_site_training_levels_input
    )


@router.post("/upload_logo/{school_site_id}", response_model=school_site_schemas.SchoolSite)
@require_permissions([PermissionEnum.UPDATE_SCHOOL_SITE])
def upload_logo(
    school_site_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Télécharger un logo pour un site scolaire.

    Permet de télécharger un logo pour un établissement scolaire.

    Args:
        school_site_id (int): ID du site scolaire.
        file (UploadFile): Fichier logo à télécharger.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant le téléchargement.

    Returns:
        SchoolSite: Objet représentant le site scolaire mis à jour.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    return school_site_service.upload_logo(db=db, school_site_id=school_site_id, file=file)


@router.post("/upload_signature/{school_site_id}", response_model=school_site_schemas.SchoolSite)
@require_permissions([PermissionEnum.UPDATE_SCHOOL_SITE])
def upload_signature(
    school_site_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Télécharger une signature pour un site scolaire.

    Permet de télécharger une signature pour un établissement scolaire.

    Args:
        school_site_id (int): ID du site scolaire.
        file (UploadFile): Fichier signature à télécharger.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant le téléchargement.

    Returns:
        SchoolSite: Objet représentant le site scolaire mis à jour.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    return school_site_service.upload_signature(db=db, school_site_id=school_site_id, file=file)


@router.get("/logo/{file_name}", response_model=school_site_schemas.SchoolSite)
def get_logo(
    file_name: str,
    db: Session = Depends(get_db)
):
    """
    Récupérer le logo d'un site scolaire.

    Permet de récupérer le logo d'un établissement scolaire.

    Args:
        file_name (str): Nom du fichier logo.
        db (Session): Session de base de données SQLAlchemy.

    Returns:
        SchoolSite: Objet représentant le site scolaire avec le logo.

    Raises:
        HTTPException:
            - 404 si le logo n'existe pas
    """
    return school_site_service.get_logo(db=db, file_name=file_name)


@router.get("/signature/{file_name}", response_model=school_site_schemas.SchoolSite)
def get_signature(
    file_name: str,
    db: Session = Depends(get_db)
):
    """
    Récupérer la signature d'un site scolaire.

    Permet de récupérer la signature d'un établissement scolaire.

    Args:
        file_name (str): Nom du fichier signature.
        db (Session): Session de base de données SQLAlchemy.

    Returns:
        SchoolSite: Objet représentant le site scolaire avec la signature.

    Raises:
        HTTPException:
            - 404 si la signature n'existe pas
    """
    return school_site_service.get_signature(db=db, file_name=file_name)

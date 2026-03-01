from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.decorators.v1.permissions import require_permissions
from app.services.v1 import school_service, country_service
from app.utils.database import get_db
from app.schemas.v1 import school as school_schemas
from app.schemas.v1 import user as user_schemas
from app.schemas.v1 import school_site_training_level as school_site_training_level_schemas

from app.utils.auth import get_current_user
from app.utils.enums.permissions_enum import PermissionEnum


router = APIRouter(prefix="/schools")


@router.post("/", response_model=school_schemas.School)
@require_permissions([PermissionEnum.CREATE_SCHOOL])
def create_school(
    school: school_schemas.SchoolInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Créer une nouvelle école dans le système.

    Cette fonction permet d'enregistrer un établissement scolaire avec ses informations
    de base. Nécessite la permission CREATE_SCHOOL.

    Args:
        school (SchoolInput): 
            Données de l'école contenant :
            - name (str): Nom de l'établissement
            - email (str): Email de contact
            - phone (str): Numéro de téléphone
            - type (str): Type d'école (publique, privée, etc.)
            - website (Optional[str]): Site web
            - country_id (int): ID du pays
            - city_id (int): ID de la ville
            - address (str): Adresse physique
            - user_id (int): ID de l'administrateur responsable
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant la création.

    Returns:
        School: Objet représentant l'école créée.

    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 409 si l'école existe déjà
    """
    return school_service.create_school(db=db, school=school, current_user=current_user)


@router.get("/", response_model=List[school_schemas.School])
@require_permissions([PermissionEnum.READ_SCHOOL_SA, PermissionEnum.READ_SCHOOL], _or=True)
def read_schools(
    search: Optional[str] = "",
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Lister les écoles avec recherche et pagination.

    Retourne une liste paginée de toutes les écoles enregistrées,
    avec possibilité de recherche textuelle. Accessible avec l'une
    des permissions READ_SCHOOL_SA ou READ_SCHOOL.

    Args:
        search (Optional[str]): Terme de recherche (nom, email, etc.).
        skip (Optional[int]): Offset de pagination.
        limit (Optional[int]): Limite de résultats par page.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant la requête.

    Returns:
        List[School]: Liste paginée des écoles.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    schools = school_service.get_schools(db, search=search, skip=skip, limit=limit)
    return schools


@router.get("/by_country/{country_id}", response_model=List[school_schemas.School])
def get_schools_by_country(
    country_id: int,
    db: Session = Depends(get_db)
):
    """
    Récupérer les écoles par pays.

    Version publique permettant d'obtenir la liste des écoles
    pour un pays spécifique, sans authentification requise.

    Args:
        country_id (int): ID du pays.
        db (Session): Session de base de données SQLAlchemy.

    Returns:
        List[School]: Liste des écoles du pays spécifié.

    Raises:
        HTTPException:
            - 404 si le pays n'existe pas
    """
    return school_service.get_schools_by_country(db, country_id)


@router.get("/all", response_model=List[school_schemas.School])
#@require_permissions([PermissionEnum.READ_SCHOOL_SA, PermissionEnum.READ_SCHOOL_SA, PermissionEnum.READ_SCHOOL_USERS], _or=True)
def get_schools(
    search: Optional[str] = '',
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
):
    """
    Récupérer la liste publique des écoles.

    Version non authentifiée permettant d'obtenir une liste paginée
    de tous les établissements scolaires enregistrés.

    Args:
        search (Optional[str]): Terme de recherche (nom, email, etc.).
        skip (Optional[int]): Offset de pagination.
        limit (Optional[int]): Limite de résultats par page.
        db (Session): Session de base de données SQLAlchemy.

    Returns:
        List[School]: Liste des écoles.

    Raises:
        HTTPException:
            - 500 en cas d'erreur serveur
    """
    schools = school_service.get_schools(db, search=search, skip=skip, limit=limit)
    return schools


@router.post("/search", response_model=List[school_schemas.School])
@require_permissions([PermissionEnum.READ_SCHOOL])
def search_schools(
    search_school: school_schemas.SearchSchoolsInput,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Rechercher des écoles en fonction de critères spécifiques.

    Permet de filtrer les écoles en fonction de critères tels que le type,
    le pays, la ville, l'utilisateur responsable, etc.

    Args:
        search_school (SearchSchoolsInput): Critères de recherche.
        skip (Optional[int]): Offset de pagination.
        limit (Optional[int]): Limite de résultats par page.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant la requête.

    Returns:
        List[School]: Liste des écoles correspondant aux critères.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    schools = school_service.search_schools(
        db,
        search_school=search_school,
        skip=skip,
        limit=limit,
        current_user=current_user,
    )
    return schools


@router.get("/{school_id}", response_model=school_schemas.School)
def read_school(
    school_id: int,
    db: Session = Depends(get_db)
):
    """
    Récupérer une école spécifique par son ID.

    Version publique permettant d'obtenir les informations d'une école
    spécifique, sans authentification requise.

    Args:
        school_id (int): ID de l'école.
        db (Session): Session de base de données SQLAlchemy.

    Returns:
        School: Objet représentant l'école.

    Raises:
        HTTPException:
            - 404 si l'école n'existe pas
    """
    return school_service.get_school(db, school_id=school_id)


@router.put("/{school_id}", response_model=school_schemas.School)
@require_permissions([PermissionEnum.UPDATE_SCHOOL])
def update_school(
    school_id: int,
    school: school_schemas.SchoolInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Mettre à jour une école existante.

    Permet de modifier les informations d'une école existante.
    Nécessite la permission UPDATE_SCHOOL.

    Args:
        school_id (int): ID de l'école à mettre à jour.
        school (SchoolInput): Nouvelles informations de l'école.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant la mise à jour.

    Returns:
        School: Objet représentant l'école mise à jour.

    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si l'école n'existe pas
    """
    return school_service.update_school(
        db=db, school_id=school_id, school=school, current_user=current_user
    )


@router.delete("/{school_id}")
@require_permissions([PermissionEnum.DELETE_SCHOOL])
def delete_school(
    school_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Supprimer une école.

    Permet de supprimer une école existante.
    Nécessite la permission DELETE_SCHOOL.

    Args:
        school_id (int): ID de l'école à supprimer.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant la suppression.

    Returns:
        dict: Confirmation de suppression.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si l'école n'existe pas
    """
    return school_service.delete_school(db=db, school_id=school_id)


@router.post("/upload_logo/{school_id}", response_model=school_schemas.School)
@require_permissions([PermissionEnum.UPDATE_SCHOOL])
def upload_logo(
    school_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Télécharger un logo pour une école.

    Permet de télécharger un logo pour une école existante.
    Nécessite la permission UPDATE_SCHOOL.

    Args:
        school_id (int): ID de l'école.
        file (UploadFile): Fichier logo à télécharger.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant le téléchargement.

    Returns:
        School: Objet représentant l'école avec le logo mis à jour.

    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si l'école n'existe pas
    """
    return school_service.upload_logo(db=db, school_id=school_id, file=file)


@router.get("/logo/{file_name}", response_model=school_schemas.School)
def get_logo(
    file_name: str,
    db: Session = Depends(get_db)
):
    """
    Récupérer le logo d'une école.

    Version publique permettant d'obtenir le logo d'une école
    spécifique, sans authentification requise.

    Args:
        file_name (str): Nom du fichier logo.
        db (Session): Session de base de données SQLAlchemy.

    Returns:
        School: Objet représentant l'école avec le logo.

    Raises:
        HTTPException:
            - 404 si le logo n'existe pas
    """
    return school_service.get_logo(db=db, file_name=file_name)


@router.post("/import_schools_filieres", response_model=List[school_schemas.School])
@require_permissions([PermissionEnum.IMPORT_SCHOOLS_AND_FILIERES])
async def import_schools_filieres(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Importer des écoles et leurs filières via un fichier.

    Cette fonction permet d'importer en masse des écoles et leurs filières associées
    à partir d'un fichier (Excel, CSV, etc.). Requiert la permission IMPORT_SCHOOLS_AND_FILIERES.
    L'utilisateur effectuant l'import est enregistré pour traçabilité.

    Args:
        file (UploadFile): Fichier contenant les données à importer.
            Doit contenir les colonnes obligatoires pour les écoles et filières.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant l'import.

    Returns:
        List[School]: Liste des écoles importées avec leurs filières.

    Raises:
        HTTPException:
            - 400 si le fichier est invalide ou mal formaté
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 422 si le fichier ne peut être traité
    """
    try:
        return await school_service.import_schools_filieres(db=db, file=file, current_user=current_user)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

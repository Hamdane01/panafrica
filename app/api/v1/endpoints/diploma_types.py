"""
Diploma Type API Endpoints

These endpoints allow managing diploma types in the system. Diploma types can be added, retrieved, updated, or deleted.

Routes:
    - POST /diploma-types: Create a new diploma type.
    - GET /diploma-types: Retrieve all diploma types (with pagination support).
    - GET /diploma-types/{diploma_type_id}: Retrieve a specific diploma type by its ID.
    - PUT /diploma-types/{diploma_type_id}: Update a diploma type by its ID.
    - DELETE /diploma-types/{diploma_type_id}: Delete a diploma type by its ID.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.decorators.v1.permissions import require_permissions
from app.services.v1 import diploma_type_service
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.schemas.v1 import diploma_type as diploma_type_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/diploma_types")


@router.post("/", response_model=diploma_type_schemas.DiplomaType)
@require_permissions([PermissionEnum.CREATE_DIPLOMA_TYPE])
def create_diploma_type(
    diploma_type: diploma_type_schemas.DiplomaTypeInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Crée un nouveau type de diplôme dans le système.
    
    Cette fonction permet aux administrateurs d'ajouter de nouveaux types de diplômes
    (ex: Licence, Master, Doctorat, etc.) dans la base de données.
    Nécessite la permission CREATE_DIPLOMA_TYPE.
    
    Args:
        diploma_type (DiplomaTypeInput): Données du type de diplôme contenant :
            - name (str): Nom complet du type (ex: "Master Professionnel")
            - code (str): Code unique du type
            - level (int): Niveau académique
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        DiplomaType: L'objet type de diplôme créé avec son ID.
    
    Raises:
        HTTPException:
            - 400: Si les données sont invalides
            - 401: Si non authentifié
            - 403: Si permissions insuffisantes
            - 409: Si le type existe déjà
    """
    return diploma_type_service.create_diploma_type(db=db, diploma_type=diploma_type)


@router.get("/{diploma_type_id}", response_model=diploma_type_schemas.DiplomaType)
@require_permissions([PermissionEnum.READ_DIPLOMA_TYPE])
def read_diploma_type(
    diploma_type_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère un type de diplôme spécifique par son ID.
    
    Permet de consulter les détails d'un type de diplôme enregistré.
    Nécessite la permission READ_DIPLOMA_TYPE.
    
    Args:
        diploma_type_id (int): ID unique du type de diplôme.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        DiplomaType: Objet contenant tous les détails du type.
    
    Raises:
        HTTPException:
            - 401: Si non authentifié
            - 403: Si permissions insuffisantes
            - 404: Si le type n'existe pas
    """
    db_diploma_type = diploma_type_service.get_diploma_type(db, diploma_type_id=diploma_type_id)
    if db_diploma_type is None:
        raise HTTPException(status_code=404, detail="Diploma type not found")
    return db_diploma_type


@router.get("/", response_model=list[diploma_type_schemas.DiplomaType])
@require_permissions([PermissionEnum.READ_DIPLOMA_TYPE_SA, PermissionEnum.READ_DIPLOMA_TYPE], _or=True)
def read_diploma_types(
    search: Optional[str] = "",
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Liste tous les types de diplômes avec recherche et pagination.
    
    Retourne les types de diplômes enregistrés dans le système.
    Nécessite soit READ_DIPLOMA_TYPE_SA soit READ_DIPLOMA_TYPE.
    
    Args:
        search (str, optional): Terme de recherche pour filtrer les résultats.
        skip (int, optional): Nombre d'enregistrements à sauter (pagination).
        limit (int, optional): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        List[DiplomaType]: Liste paginée des types de diplômes.
    
    Raises:
        HTTPException:
            - 401: Si non authentifié
            - 403: Si permissions insuffisantes
    """
    diploma_types = diploma_type_service.get_diploma_types(db, search=search, skip=skip, limit=limit)
    return diploma_types


@router.put("/{diploma_type_id}", response_model=diploma_type_schemas.DiplomaType)
@require_permissions([PermissionEnum.UPDATE_DIPLOMA_TYPE])
def update_diploma_type(
    diploma_type_id: int,
    diploma_type: diploma_type_schemas.DiplomaTypeInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Met à jour un type de diplôme existant.
    
    Permet de modifier les informations d'un type de diplôme (nom, code, niveau).
    Nécessite la permission UPDATE_DIPLOMA_TYPE.
    
    Args:
        diploma_type_id (int): ID du type à modifier.
        diploma_type (DiplomaTypeInput): Nouvelles données du type.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        DiplomaType: Objet type de diplôme mis à jour.
    
    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Type introuvable
    """
    return diploma_type_service.update_diploma_type(db=db, diploma_type_id=diploma_type_id, diploma_type=diploma_type)


@router.delete("/{diploma_type_id}")
@require_permissions([PermissionEnum.DELETE_DIPLOMA_TYPE])
def delete_diploma_type(
    diploma_type_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Supprime définitivement un type de diplôme du système.
    
    Cette action est irréversible. Nécessite la permission DELETE_DIPLOMA_TYPE.
    
    Args:
        diploma_type_id (int): ID du type à supprimer.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        dict: Confirmation avec status_code 204.
    
    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Type introuvable
            - 409: Si des dépendances existent (diplômes liés)
    """
    return diploma_type_service.delete_diploma_type(db=db, diploma_type_id=diploma_type_id)

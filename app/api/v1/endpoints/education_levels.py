"""
Education Levels API Endpoints

These endpoints allow managing education levels in the system. Education levels can be added, retrieved, updated, or deleted.

Routes:
    - POST /education_levels: Create a new education level.
    - GET /education_levels: Retrieve all education levels (with pagination support).
    - GET /education_levels/{education_level_id}: Retrieve a specific education level by its ID.
    - PUT /education_levels/{education_level_id}: Update an education level by its ID.
    - DELETE /education_levels/{education_level_id}: Delete an education level by its ID.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.decorators.v1.disable_route import disable_route
from app.decorators.v1.permissions import require_permissions
from app.services.v1 import education_level_service
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.schemas.v1 import education_level as education_level_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/education_levels")


@router.post("/", response_model=education_level_schemas.EducationLevel)
@disable_route()
def create_education_level(
    education_level: education_level_schemas.EducationLevelInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Crée un nouveau niveau d'éducation dans le système.
    
    Cette fonction permet d'ajouter des niveaux académiques (ex: Bac, Licence, Master).
    La route est désactivée par défaut (@disable_route) pour contrôle.
    
    Args:
        education_level (EducationLevelInput): Données du niveau contenant :
            - name (str): Nom du niveau (ex: "Baccalauréat")
            - level (int): Niveau hiérarchique
            - order (int): Ordre d'affichage
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        EducationLevel: L'objet niveau d'éducation créé avec son ID.
    
    Raises:
        HTTPException:
            - 400: Si les données sont invalides
            - 401: Si non authentifié
            - 403: Si route désactivée
            - 409: Si le niveau existe déjà
    """
    return education_level_service.create_education_level(db=db, education_level=education_level)


@router.get("/{education_level_id}", response_model=education_level_schemas.EducationLevel)
@disable_route()
def read_education_level(
    education_level_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère un niveau d'éducation spécifique par son ID.
    
    Permet de consulter les détails d'un niveau académique enregistré.
    La route est désactivée par défaut (@disable_route).
    
    Args:
        education_level_id (int): ID unique du niveau.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        EducationLevel: Objet contenant tous les détails du niveau.
    
    Raises:
        HTTPException:
            - 401: Si non authentifié
            - 403: Si route désactivée
            - 404: Si le niveau n'existe pas
    """
    db_education_level = education_level_service.get_education_level(db, education_level_id=education_level_id)
    if db_education_level is None:
        raise HTTPException(status_code=404, detail="Education level not found")
    return db_education_level

#OPEN
@router.get("/", response_model=list[education_level_schemas.EducationLevel])
def read_education_levels(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db)
):
    """
    Liste tous les niveaux d'éducation avec pagination.
    
    Retourne les niveaux académiques disponibles dans le système.
    Accessible sans authentification pour consultation publique.
    
    Args:
        skip (int, optional): Nombre d'enregistrements à sauter (pagination).
        limit (int, optional): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy pour accès DB.
    
    Returns:
        List[EducationLevel]: Liste paginée des niveaux, triée par 'order'.
    """
    education_levels = education_level_service.get_education_levels(db, skip=skip, limit=limit)
    return education_levels


@router.put("/{education_level_id}", response_model=education_level_schemas.EducationLevel)
@disable_route()
def update_education_level(
    education_level_id: int,
    education_level: education_level_schemas.EducationLevelInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Met à jour un niveau d'éducation existant.
    
    Permet de modifier les informations d'un niveau académique.
    La route est désactivée par défaut (@disable_route).
    
    Args:
        education_level_id (int): ID du niveau à modifier.
        education_level (EducationLevelInput): Nouvelles données du niveau.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        EducationLevel: Objet niveau mis à jour.
    
    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Route désactivée
            - 404: Niveau introuvable
    """
    return education_level_service.update_education_level(db=db, education_level_id=education_level_id, education_level=education_level)


@router.delete("/{education_level_id}")
@disable_route()
def delete_education_level(
    education_level_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Supprime définitivement un niveau d'éducation du système.
    
    Cette action est irréversible. La route est désactivée par défaut (@disable_route).
    
    Args:
        education_level_id (int): ID du niveau à supprimer.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        dict: Confirmation avec status_code 204.
    
    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Route désactivée
            - 404: Niveau introuvable
            - 409: Si des dépendances existent (formations liées)
    """
    return education_level_service.delete_education_level(db=db, education_level_id=education_level_id)

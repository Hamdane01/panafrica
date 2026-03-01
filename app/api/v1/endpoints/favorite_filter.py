"""
Favorite Filter API Endpoints

These endpoints allow students to manage their favorite filters in the system. 
Students can create, retrieve, update, or delete their personal filters.
All endpoints require student authentication.

Routes:
    - POST /create: Create a new favorite filter for the authenticated student.
    - GET /list: Retrieve all favorite filters for the authenticated student.
    - PUT /{filter_id}/update: Update a specific favorite filter by ID.
    - DELETE /{filter_id}/delete: Delete a favorite filter by ID.
    - DELETE /delete_by_name/{filter_name}: Delete a favorite filter by name.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.services.v1.favorite_filter_service import (
    create_favorite_filter,
    get_favorite_filters,
    update_favorite_filter,
    delete_favorite_filter,
    delete_favorite_filter_by_name
)
from app.schemas.v1.favorite_filter import FavoriteFilterCreate, FavoriteFilterUpdate, FavoriteFilterResponse
from app.utils.database import get_db
from app.schemas.v1 import student as student_schemas
from app.utils.auth import get_current_student  # Import for authentication

router = APIRouter(prefix="/favorite_filter")

@router.post("/create", response_model=FavoriteFilterResponse)
def create_filter(
    filter_data: FavoriteFilterCreate,
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student)
):
    """
    Crée un nouveau filtre favori pour l'étudiant authentifié.
    
    Permet à un étudiant d'enregistrer un filtre de recherche personnalisé
    (ex: "Mes formations préférées") avec ses critères.
    
    Args:
        filter_data (FavoriteFilterCreate): Données du filtre contenant :
            - name (str): Nom du filtre
            - criteria (dict): Critères de recherche au format JSON
        db (Session): Session SQLAlchemy pour accès DB.
        current_student (Student): Étudiant authentifié.
    
    Returns:
        FavoriteFilterResponse: Le filtre créé avec son ID et métadonnées.
    
    Raises:
        HTTPException:
            - 400: Si les données sont invalides
            - 401: Si non authentifié
            - 409: Si un filtre avec ce nom existe déjà
    """
    return create_favorite_filter(db, current_student.id, filter_data)

@router.get("/list", response_model=List[FavoriteFilterResponse])
def get_filters(
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student)
):
    """
    Récupère tous les filtres favoris de l'étudiant authentifié.
    
    Retourne la liste complète des filtres enregistrés par l'étudiant.
    
    Args:
        db (Session): Session SQLAlchemy pour accès DB.
        current_student (Student): Étudiant authentifié.
    
    Returns:
        List[FavoriteFilterResponse]: Liste des filtres avec leurs critères.
    
    Raises:
        HTTPException:
            - 401: Si non authentifié
    """
    return get_favorite_filters(db, current_student.id)

@router.put("/{filter_id}/update", response_model=FavoriteFilterResponse)
def update_filter(
    filter_id: int,
    update_data: FavoriteFilterUpdate,
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student)
):
    """
    Met à jour un filtre favori existant.
    
    Permet de modifier le nom ou les critères d'un filtre enregistré.
    Seul le propriétaire du filtre peut le modifier.
    
    Args:
        filter_id (int): ID du filtre à modifier.
        update_data (FavoriteFilterUpdate): Nouvelles données du filtre.
        db (Session): Session SQLAlchemy pour accès DB.
        current_student (Student): Étudiant authentifié.
    
    Returns:
        FavoriteFilterResponse: Le filtre mis à jour.
    
    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Si non authentifié
            - 403: Si l'étudiant n'est pas propriétaire
            - 404: Si le filtre n'existe pas
    """
    return update_favorite_filter(db, current_student.id, filter_id, update_data)

@router.delete("/{filter_id}/delete")
def delete_filter(
    filter_id: int,
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student)
):
    """
    Supprime un filtre favori par son ID.
    
    Cette action est définitive. Seul le propriétaire peut supprimer le filtre.
    
    Args:
        filter_id (int): ID du filtre à supprimer.
        db (Session): Session SQLAlchemy pour accès DB.
        current_student (Student): Étudiant authentifié.
    
    Returns:
        dict: Confirmation avec status_code 204.
    
    Raises:
        HTTPException:
            - 401: Si non authentifié
            - 403: Si l'étudiant n'est pas propriétaire
            - 404: Si le filtre n'existe pas
    """
    return delete_favorite_filter(db, current_student.id, filter_id)

@router.delete("/delete_by_name/{filter_name}")
def delete_filter_by_name(
    filter_name: str,
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student)
):
    """
    Supprime un filtre favori par son nom.
    
    Alternative à la suppression par ID, utile pour une suppression plus intuitive.
    Seul le propriétaire peut supprimer le filtre.
    
    Args:
        filter_name (str): Nom exact du filtre à supprimer.
        db (Session): Session SQLAlchemy pour accès DB.
        current_student (Student): Étudiant authentifié.
    
    Returns:
        dict: Confirmation avec status_code 204.
    
    Raises:
        HTTPException:
            - 401: Si non authentifié
            - 403: Si l'étudiant n'est pas propriétaire
            - 404: Si le filtre n'existe pas
    """
    return delete_favorite_filter_by_name(db, current_student.id, filter_name)
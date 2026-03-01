"""
City API Endpoints

These endpoints allow for managing cities in the system. Cities can be added, retrieved, updated, or deleted. There's also support for searching cities by country or nationality.

Routes:
    - POST /cities: Create a new city.
    - GET /cities: Retrieve all cities (with pagination support).
    - GET /cities/search: Search for cities by country or nationality.
    - GET /cities/{city_id}: Retrieve a specific city by its ID.
    - PUT /cities/{city_id}: Update a city by its ID.
    - DELETE /cities/{city_id}: Delete a city by its ID.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.decorators.v1.disable_route import disable_route
from app.decorators.v1.permissions import require_permissions
from app.services.v1 import city_service
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.schemas.v1 import city as city_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/cities")


@router.post("/", response_model=city_schemas.City)
@disable_route()
def create_city(
    city: city_schemas.CityInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Crée une nouvelle ville dans la base de données.

    Cette route est actuellement désactivée (@disable_route).

    Args:
        city (CityInput): 
            - name (str): Nom de la ville
            - country_id (int): ID du pays associé
        db (Session): Session SQLAlchemy injectée comme dépendance.
        current_user (User): Utilisateur authentifié extrait du token.

    Returns:
        City: La ville nouvellement créée avec son ID.

    Raises:
        HTTPException: 
            - 400 si les données sont invalides
            - 403 si la route est désactivée
    """
    return city_service.create_city(db=db, city=city)


@router.post("/search", response_model=list[city_schemas.City])
def search_cities(
    search_city: city_schemas.SearchCitiesInput,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
):
    """
    Recherche des villes par pays ou nationalité.

    Cette fonction permet de filtrer les villes selon un pays ou une nationalité,
    avec prise en charge de la pagination.

    Args:
        search_city (SearchCitiesInput): 
            - country_id (int, optional): ID du pays pour filtrer
            - nationality_id (int, optional): ID de la nationalité pour filtrer
        skip (int, optional): Nombre d'enregistrements à sauter (défaut: 0).
        limit (int, optional): Nombre maximum d'enregistrements à retourner (défaut: 10).
        db (Session): Session SQLAlchemy injectée comme dépendance.

    Returns:
        List[City]: Liste des villes correspondant aux critères.

    Raises:
        HTTPException: 
            - 400 si aucun critère de recherche n'est fourni
    """
    cities = city_service.search_cities(db, search_city=search_city, skip=skip, limit=limit)
    return cities


@router.get("/{city_id}", response_model=city_schemas.City)
def read_city(
    city_id: int,
    db: Session = Depends(get_db),
):
    """
    Récupère une ville spécifique par son ID.

    Cette fonction retourne les détails complets d'une ville existante.

    Args:
        city_id (int): ID de la ville à récupérer.
        db (Session): Session SQLAlchemy injectée comme dépendance.

    Returns:
        City: La ville correspondant à l'ID fourni.

    Raises:
        HTTPException: 
            - 404 si la ville n'est pas trouvée
            - 500 en cas d'erreur interne
    """
    db_city = city_service.get_city(db, city_id=city_id)
    if db_city is None:
        raise HTTPException(status_code=404, detail="City not found")
    return db_city


@router.get("/", response_model=list[city_schemas.City])
def read_cities(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
):
    """
    Récupère la liste des villes avec pagination.

    Cette fonction retourne toutes les villes enregistrées dans la base de données,
    avec possibilité de pagination.

    Args:
        skip (int, optional): Nombre d'enregistrements à sauter (défaut: 0).
        limit (int, optional): Nombre maximum d'enregistrements à retourner (défaut: 10).
        db (Session): Session SQLAlchemy injectée comme dépendance.

    Returns:
        List[City]: Liste des villes avec leurs détails.

    Raises:
        HTTPException: 
            - 500 en cas d'erreur interne
    """
    cities = city_service.get_cities(db, skip=skip, limit=limit)
    return cities


@router.put("/{city_id}", response_model=city_schemas.City)
@disable_route()
def update_city(
    city_id: int,
    city: city_schemas.CityInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Met à jour une ville existante.

    Cette route est actuellement désactivée (@disable_route).

    Args:
        city_id (int): ID de la ville à modifier.
        city (CityInput): 
            - name (str): Nouveau nom de la ville
            - country_id (int): Nouvel ID de pays associé
        db (Session): Session SQLAlchemy injectée comme dépendance.
        current_user (User): Utilisateur authentifié extrait du token.

    Returns:
        City: La ville mise à jour avec ses nouvelles informations.

    Raises:
        HTTPException: 
            - 404 si la ville n'est pas trouvée
            - 403 si la route est désactivée
            - 400 si les données sont invalides
    """
    return city_service.update_city(db=db, city_id=city_id, city=city)


@router.delete("/{city_id}")
@disable_route()
def delete_city(
    city_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Supprime une ville par son ID.

    Cette route est actuellement désactivée (@disable_route).

    Args:
        city_id (int): ID de la ville à supprimer.
        db (Session): Session SQLAlchemy injectée comme dépendance.
        current_user (User): Utilisateur authentifié extrait du token.

    Returns:
        dict: Message de confirmation de suppression.

    Raises:
        HTTPException: 
            - 404 si la ville n'est pas trouvée
            - 403 si la route est désactivée
            - 500 en cas d'erreur lors de la suppression
    """
    return city_service.delete_city(db=db, city_id=city_id)

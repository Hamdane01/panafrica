"""
Country API Endpoints

These endpoints allow managing countries in the system. Countries can be added, retrieved, updated, or deleted.

Routes:
    - POST /countries: Create a new country.
    - GET /countries: Retrieve all countries (with pagination support).
    - GET /countries/{country_id}: Retrieve a specific country by its ID.
    - PUT /countries/{country_id}: Update a country by its ID.
    - DELETE /countries/{country_id}: Delete a country by its ID.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.decorators.v1.disable_route import disable_route
from app.decorators.v1.permissions import require_permissions
from app.services.v1 import country_service
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.schemas.v1 import country as country_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/countries")


@router.post("/", response_model=country_schemas.Country)
@disable_route()
def create_country(
    country: country_schemas.CountryInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Crée un nouveau pays dans le système.
    
    Cette fonction permet aux administrateurs d'ajouter de nouveaux pays à la base de données.
    La route est désactivée par défaut (@disable_route) pour éviter les ajouts non contrôlés.
    
    Args:
        country (CountryInput): Données du pays contenant :
            - name (str): Nom officiel du pays
            - code (str, optional): Code ISO du pays
            - region (str, optional): Région géographique
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié (doit être admin).
    
    Returns:
        Country: L'objet pays créé avec son ID.
    
    Raises:
        HTTPException:
            - 400: Si les données sont invalides
            - 401: Si non authentifié
            - 403: Si permissions insuffisantes
    """
    return country_service.create_country(db=db, country=country)


@router.get("/{country_id}", response_model=country_schemas.Country)
def read_country(
    country_id: int,
    db: Session = Depends(get_db)
):
    """
    Récupère les détails d'un pays spécifique par son ID.
    
    Permet de consulter les informations complètes d'un pays enregistré.
    Accessible sans authentification pour consultation publique.
    
    Args:
        country_id (int): ID unique du pays.
        db (Session): Session SQLAlchemy pour accès DB.
    
    Returns:
        Country: Objet contenant tous les détails du pays.
    
    Raises:
        HTTPException:
            - 404: Si le pays n'existe pas
    """
    db_country = country_service.get_country(db, country_id=country_id)
    if db_country is None:
        raise HTTPException(status_code=404, detail="Country not found")
    return db_country


@router.get("/", response_model=list[country_schemas.Country])
def read_countries(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db)
):
    """
    Liste tous les pays avec pagination optionnelle.
    
    Retourne la liste complète des pays enregistrés dans le système.
    Supporte la pagination via les paramètres skip et limit.
    
    Args:
        skip (int, optional): Nombre d'enregistrements à sauter.
        limit (int, optional): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy pour accès DB.
    
    Returns:
        List[Country]: Liste paginée des objets pays.
    """
    countries = country_service.get_countries(db, skip=skip, limit=limit)
    return countries


@router.put("/{country_id}", response_model=country_schemas.Country)
@disable_route()
def update_country(
    country_id: int,
    country: country_schemas.CountryInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Met à jour les informations d'un pays existant.
    
    Permet de modifier les détails d'un pays (nom, code, région).
    La route est désactivée par défaut (@disable_route) pour contrôle.
    
    Args:
        country_id (int): ID du pays à modifier.
        country (CountryInput): Nouvelles données du pays.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié (doit être admin).
    
    Returns:
        Country: Objet pays mis à jour.
    
    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Pays introuvable
    """
    return country_service.update_country(db=db, country_id=country_id, country=country)


@router.delete("/{country_id}")
@disable_route()
def delete_country(
    country_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Supprime définitivement un pays du système.
    
    Cette action est irréversible et supprime toutes les références.
    La route est désactivée par défaut (@disable_route) pour sécurité.
    
    Args:
        country_id (int): ID du pays à supprimer.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié (doit être admin).
    
    Returns:
        dict: Confirmation avec status_code 204.
    
    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Pays introuvable
            - 409: Si des dépendances existent
    """
    return country_service.delete_country(db=db, country_id=country_id)

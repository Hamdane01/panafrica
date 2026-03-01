"""
Currency API Endpoints

These endpoints allow managing currencies in the system. Currencies can be added, retrieved, updated, or deleted.

Routes:
    - POST /currencies: Create a new currency.
    - GET /currencies: Retrieve all currencies (with pagination support).
    - GET /currencies/{currency_id}: Retrieve a specific currency by its ID.
    - PUT /currencies/{currency_id}: Update a currency by its ID.
    - DELETE /currencies/{currency_id}: Delete a currency by its ID.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.decorators.v1.disable_route import disable_route
from app.decorators.v1.permissions import require_permissions
from app.services.v1 import currency_service
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.schemas.v1 import currency as currency_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/currencies")


@router.post("/", response_model=currency_schemas.Currency)
@require_permissions([PermissionEnum.NOT_ALLOWED])
def create_currency(
    currency: currency_schemas.CurrencyInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Crée une nouvelle devise dans le système.
    
    Cette fonction permet d'ajouter des devises à la base de données.
    Actuellement restreinte par @require_permissions(NOT_ALLOWED).
    
    Args:
        currency (CurrencyInput): Données de la devise contenant :
            - code (str): Code ISO 4217 (3 lettres)
            - name (str): Nom complet de la devise
            - symbol (str, optional): Symbole monétaire (€, $, etc.)
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        Currency: L'objet devise créé avec son ID.
    
    Raises:
        HTTPException:
            - 400: Si les données sont invalides
            - 401: Si non authentifié
            - 403: Permission refusée (NOT_ALLOWED)
    """
    return currency_service.create_currency(db=db, currency=currency)


@router.get("/{currency_id}", response_model=currency_schemas.Currency)
@require_permissions([PermissionEnum.NOT_ALLOWED])
def read_currency(
    currency_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les détails d'une devise spécifique par son ID.
    
    Permet de consulter les informations complètes d'une devise enregistrée.
    Actuellement restreinte par @require_permissions(NOT_ALLOWED).
    
    Args:
        currency_id (int): ID unique de la devise.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        Currency: Objet contenant tous les détails de la devise.
    
    Raises:
        HTTPException:
            - 401: Si non authentifié
            - 403: Permission refusée (NOT_ALLOWED)
            - 404: Si la devise n'existe pas
    """
    db_currency = currency_service.get_currency(db, currency_id=currency_id)
    if db_currency is None:
        raise HTTPException(status_code=404, detail="Currency not found")
    return db_currency


@router.get("/", response_model=list[currency_schemas.Currency])
def read_currencies(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db)
):
    """
    Liste toutes les devises avec pagination optionnelle.
    
    Retourne la liste complète des devises enregistrées dans le système.
    Supporte la pagination via les paramètres skip et limit.
    
    Args:
        skip (int, optional): Nombre d'enregistrements à sauter.
        limit (int, optional): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy pour accès DB.
    
    Returns:
        List[Currency]: Liste paginée des objets devise.
    """
    currencies = currency_service.get_currencies(db, skip=skip, limit=limit)
    return currencies


@router.put("/{currency_id}", response_model=currency_schemas.Currency)
@disable_route()
def update_currency(
    currency_id: int,
    currency: currency_schemas.CurrencyInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Met à jour les informations d'une devise existante.
    
    Permet de modifier les détails d'une devise (code, nom, symbole).
    La route est désactivée par défaut (@disable_route) pour contrôle.
    
    Args:
        currency_id (int): ID de la devise à modifier.
        currency (CurrencyInput): Nouvelles données de la devise.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        Currency: Objet devise mis à jour.
    
    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Route désactivée
            - 404: Devise introuvable
    """
    return currency_service.update_currency(db=db, currency_id=currency_id, currency=currency)


@router.delete("/{currency_id}")
@disable_route()
def delete_currency(
    currency_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Supprime définitivement une devise du système.
    
    Cette action est irréversible. La route est désactivée par défaut (@disable_route).
    
    Args:
        currency_id (int): ID de la devise à supprimer.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        dict: Confirmation avec status_code 204.
    
    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Route désactivée
            - 404: Devise introuvable
            - 409: Si des dépendances existent (pays utilisant cette devise)
    """
    return currency_service.delete_currency(db=db, currency_id=currency_id)

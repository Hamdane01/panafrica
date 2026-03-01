"""
Domains API Endpoints

These endpoints allow managing domains in the system. Domains can be added, retrieved, updated, or deleted.

Routes:
    - POST /domains: Create a new domain.
    - GET /domains: Retrieve all domains (with pagination support).
    - GET /domains/{domain_id}: Retrieve a specific domain by its ID.
    - PUT /domains/{domain_id}: Update a domain by its ID.
    - DELETE /domains/{domain_id}: Delete a domain by its ID.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.decorators.v1.permissions import require_permissions
from app.services.v1 import domain_service
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.schemas.v1 import domain as domain_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/domains")


@router.post("/", response_model=domain_schemas.Domain)
@require_permissions([PermissionEnum.CREATE_DOMAIN])
def create_domain(
    domain: domain_schemas.DomainInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Crée un nouveau domaine académique dans le système.
    
    Cette fonction permet d'ajouter des domaines d'étude (ex: Informatique, Médecine).
    Nécessite la permission CREATE_DOMAIN.
    
    Args:
        domain (DomainInput): Données du domaine contenant :
            - name (str): Nom complet du domaine
            - code (str): Code unique du domaine
            - description (str, optional): Description détaillée
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        Domain: L'objet domaine créé avec son ID.
    
    Raises:
        HTTPException:
            - 400: Si les données sont invalides
            - 401: Si non authentifié
            - 403: Si permissions insuffisantes
            - 409: Si le domaine existe déjà
    """
    return domain_service.create_domain(db=db, domain=domain)


@router.get("/{domain_id}", response_model=domain_schemas.Domain)
@require_permissions([PermissionEnum.READ_DOMAIN])
def read_domain(
    domain_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère un domaine académique spécifique par son ID.
    
    Permet de consulter les détails d'un domaine enregistré.
    Nécessite la permission READ_DOMAIN.
    
    Args:
        domain_id (int): ID unique du domaine.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        Domain: Objet contenant tous les détails du domaine.
    
    Raises:
        HTTPException:
            - 401: Si non authentifié
            - 403: Si permissions insuffisantes
            - 404: Si le domaine n'existe pas
    """
    db_domain = domain_service.get_domain(db, domain_id=domain_id)
    if db_domain is None:
        raise HTTPException(status_code=404, detail="Domain not found")
    return db_domain

#OPEN
@router.get("/", response_model=list[domain_schemas.Domain])
def read_domains(
    search: Optional[str] = "",
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db)
):
    """
    Liste tous les domaines académiques avec recherche et pagination.
    
    Retourne les domaines d'étude disponibles dans le système.
    Accessible sans authentification pour consultation publique.
    
    Args:
        search (str, optional): Terme de recherche pour filtrer les résultats.
        skip (int, optional): Nombre d'enregistrements à sauter (pagination).
        limit (int, optional): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy pour accès DB.
    
    Returns:
        List[Domain]: Liste paginée des domaines.
    """
    domains = domain_service.get_domains(db, search=search, skip=skip, limit=limit)
    return domains


@router.put("/{domain_id}", response_model=domain_schemas.Domain)
@require_permissions([PermissionEnum.UPDATE_DOMAIN])
def update_domain(
    domain_id: int,
    domain: domain_schemas.DomainInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Met à jour un domaine académique existant.
    
    Permet de modifier les informations d'un domaine (nom, code, description).
    Nécessite la permission UPDATE_DOMAIN.
    
    Args:
        domain_id (int): ID du domaine à modifier.
        domain (DomainInput): Nouvelles données du domaine.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        Domain: Objet domaine mis à jour.
    
    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Domaine introuvable
    """
    return domain_service.update_domain(db=db, domain_id=domain_id, domain=domain)


@router.delete("/{domain_id}")
@require_permissions([PermissionEnum.DELETE_DOMAIN])
def delete_domain(
    domain_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Supprime définitivement un domaine académique du système.
    
    Cette action est irréversible. Nécessite la permission DELETE_DOMAIN.
    
    Args:
        domain_id (int): ID du domaine à supprimer.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        dict: Confirmation avec status_code 204.
    
    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Domaine introuvable
            - 409: Si des dépendances existent (formations liées)
    """
    return domain_service.delete_domain(db=db, domain_id=domain_id)

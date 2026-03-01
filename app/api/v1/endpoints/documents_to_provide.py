"""
Documents to Provide API Endpoints

These endpoints allow managing documents required to be provided in the system. Documents can be added, retrieved, updated, or deleted.

Routes:
    - POST /documents_to_provide: Create a new document to provide.
    - GET /documents_to_provide: Retrieve all documents to provide (with pagination support).
    - GET /documents_to_provide/{document_to_provide_id}: Retrieve a specific document to provide by its ID.
    - PUT /documents_to_provide/{document_to_provide_id}: Update a document to provide by its ID.
    - DELETE /documents_to_provide/{document_to_provide_id}: Delete a document to provide by its ID.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.decorators.v1.permissions import require_permissions
from app.services.v1 import document_to_provide_service
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.schemas.v1 import document_to_provide as document_to_provide_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/documents_to_provide")


@router.post("/", response_model=document_to_provide_schemas.DocumentToProvide)
@require_permissions([PermissionEnum.CREATE_DOCUMENT_TO_PROVIDE])
def create_document_to_provide(
    document_to_provide: document_to_provide_schemas.DocumentToProvideInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Crée un nouveau document à fournir dans le système.
    
    Cette fonction permet d'ajouter des documents requis pour les candidatures
    (ex: CV, diplôme, lettre de motivation). Nécessite la permission CREATE_DOCUMENT_TO_PROVIDE.
    
    Args:
        document_to_provide (DocumentToProvideInput): Données du document contenant :
            - name (str): Nom du document (ex: "Diplôme de Master")
            - description (str): Description détaillée
            - is_required (bool): Si le document est obligatoire
            - copies_number (int): Nombre de copies requises
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        DocumentToProvide: L'objet document créé avec son ID.
    
    Raises:
        HTTPException:
            - 400: Si les données sont invalides
            - 401: Si non authentifié
            - 403: Si permissions insuffisantes
            - 409: Si le document existe déjà
    """
    return document_to_provide_service.create_document_to_provide(
        db=db, document_to_provide=document_to_provide
    )


@router.get("/{document_to_provide_id}", response_model=document_to_provide_schemas.DocumentToProvide)
@require_permissions([PermissionEnum.READ_DOCUMENT_TO_PROVIDE])
def read_document_to_provide(
    document_to_provide_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère un document à fournir spécifique par son ID.
    
    Permet de consulter les détails d'un document requis.
    Nécessite la permission READ_DOCUMENT_TO_PROVIDE.
    
    Args:
        document_to_provide_id (int): ID unique du document.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        DocumentToProvide: Objet contenant tous les détails du document.
    
    Raises:
        HTTPException:
            - 401: Si non authentifié
            - 403: Si permissions insuffisantes
            - 404: Si le document n'existe pas
    """
    db_document = document_to_provide_service.get_document_to_provide(
        db, document_to_provide_id=document_to_provide_id
    )
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return db_document


@router.get("/", response_model=list[document_to_provide_schemas.DocumentToProvide])
def read_documents_to_provide(
    search: Optional[str] = "",
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db)
):
    """
    Liste tous les documents à fournir avec recherche et pagination.
    
    Retourne les documents requis pour les candidatures.
    Accessible sans authentification pour consultation publique.
    
    Args:
        search (str, optional): Terme de recherche pour filtrer les résultats.
        skip (int, optional): Nombre d'enregistrements à sauter (pagination).
        limit (int, optional): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy pour accès DB.
    
    Returns:
        List[DocumentToProvide]: Liste paginée des documents requis.
    """
    return document_to_provide_service.get_documents_to_provide(
        db, search=search, skip=skip, limit=limit
    )


@router.put("/{document_to_provide_id}", response_model=document_to_provide_schemas.DocumentToProvide)
@require_permissions([PermissionEnum.UPDATE_DOCUMENT_TO_PROVIDE])
def update_document_to_provide(
    document_to_provide_id: int,
    document_to_provide: document_to_provide_schemas.DocumentToProvideInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Met à jour un document à fournir existant.
    
    Permet de modifier les informations d'un document requis.
    Nécessite la permission UPDATE_DOCUMENT_TO_PROVIDE.
    
    Args:
        document_to_provide_id (int): ID du document à modifier.
        document_to_provide (DocumentToProvideInput): Nouvelles données du document.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        DocumentToProvide: Objet document mis à jour.
    
    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Document introuvable
    """
    return document_to_provide_service.update_document_to_provide(
        db=db, 
        document_to_provide_id=document_to_provide_id, 
        document_to_provide=document_to_provide
    )


@router.delete("/{document_to_provide_id}")
@require_permissions([PermissionEnum.DELETE_DOCUMENT_TO_PROVIDE])
def delete_document_to_provide(
    document_to_provide_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Supprime définitivement un document à fournir du système.
    
    Cette action est irréversible. Nécessite la permission DELETE_DOCUMENT_TO_PROVIDE.
    
    Args:
        document_to_provide_id (int): ID du document à supprimer.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        dict: Confirmation avec status_code 204.
    
    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Document introuvable
            - 409: Si des dépendances existent (candidatures liées)
    """
    return document_to_provide_service.delete_document_to_provide(
        db=db, document_to_provide_id=document_to_provide_id
    )

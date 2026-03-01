"""
Motifs API Endpoints

These endpoints allow managing motifs in the system. Motifs can be added, retrieved, updated, rejected, or deleted.

Routes:
    - POST /motifs: Create a new motif.
    - GET /motifs: Retrieve all motifs (with pagination support).
    - GET /motifs/{motif_id}: Retrieve a specific motif by its ID.
    - PUT /motifs/{motif_id}: Update a motif by its ID.
    - DELETE /motifs/{motif_id}: Delete a motif by its ID.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.decorators.v1.permissions import require_permissions
from app.services.v1 import motif_service
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.schemas.v1 import motif as motif_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/motifs")


@router.post("/", response_model=motif_schemas.Motif)
@require_permissions([PermissionEnum.CREATE_MOTIF])
def create_motif(
    motif: motif_schemas.MotifInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Crée un nouveau motif dans le système.
    
    Cette fonction permet d'enregistrer un nouveau motif (raison, catégorie)
    qui pourra être utilisé dans différentes fonctionnalités de l'application.
    
    Args:
        motif (MotifInput): Données du motif à créer contenant :
            - name: Nom/description du motif
            - category: Catégorie du motif (optionnel)
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur actuellement authentifié.
    
    Returns:
        Motif: Objet représentant le motif créé avec son ID.
    
    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas la permission CREATE_MOTIF
    """
    return motif_service.create_motif(db=db, motif=motif)


@router.get("/{motif_id}", response_model=motif_schemas.Motif)
@require_permissions([PermissionEnum.READ_MOTIF])
def read_motif(
    motif_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère un motif spécifique par son ID.
    
    Cette fonction permet d'obtenir les détails complets d'un motif
    en utilisant son identifiant unique.
    
    Args:
        motif_id (int): Identifiant unique du motif à récupérer.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur actuellement authentifié.
    
    Returns:
        Motif: Détails complets du motif demandé.
    
    Raises:
        HTTPException:
            - 404 si le motif n'est pas trouvé
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas la permission READ_MOTIF
    """
    db_motif = motif_service.get_motif(db, motif_id=motif_id)
    if db_motif is None:
        raise HTTPException(status_code=404, detail="Motif not found")
    return db_motif


@router.get("/", response_model=list[motif_schemas.Motif])
def read_motifs(
    search: Optional[str] = "",
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db)
):
    """
    Récupère tous les motifs avec pagination et filtrage optionnels.
    
    Cette fonction retourne la liste complète des motifs enregistrés
    avec possibilité de pagination (skip/limit) et de filtrage par recherche textuelle.
    
    Args:
        search (str, optional): Terme de recherche pour filtrer les motifs.
        skip (int, optional): Nombre d'enregistrements à sauter (pagination).
        limit (int, optional): Nombre maximum d'enregistrements à retourner.
        db (Session): Session de base de données SQLAlchemy.
    
    Returns:
        List[Motif]: Liste des motifs correspondants aux critères.
    
    Raises:
        HTTPException:
            - 400 en cas d'erreur lors de la récupération
    """
    motifs = motif_service.get_motifs(db, search=search, skip=skip, limit=limit)
    return motifs


@router.put("/{motif_id}", response_model=motif_schemas.Motif)
@require_permissions([PermissionEnum.UPDATE_MOTIF])
def update_motif(
    motif_id: int,
    motif: motif_schemas.MotifInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Met à jour un motif existant.
    
    Cette fonction permet de modifier les informations d'un motif existant
    (nom, catégorie) en utilisant son identifiant unique.
    
    Args:
        motif_id (int): Identifiant unique du motif à modifier.
        motif (MotifInput): Nouvelles données du motif contenant :
            - name: Nouveau nom/description
            - category: Nouvelle catégorie (optionnel)
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur actuellement authentifié.
    
    Returns:
        Motif: Motif mis à jour avec les nouvelles informations.
    
    Raises:
        HTTPException:
            - 404 si le motif n'est pas trouvé
            - 400 si les données sont invalides
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas la permission UPDATE_MOTIF
    """
    updated_motif = motif_service.update_motif(db=db, motif_id=motif_id, motif=motif)
    if updated_motif is None:
        raise HTTPException(status_code=404, detail="Motif not found")
    return updated_motif


@router.delete("/{motif_id}")
@require_permissions([PermissionEnum.DELETE_MOTIF])
def delete_motif(
    motif_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Supprime un motif existant.
    
    Cette fonction permet de supprimer définitivement un motif
    du système en utilisant son identifiant unique.
    
    Args:
        motif_id (int): Identifiant unique du motif à supprimer.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur actuellement authentifié.
    
    Returns:
        Motif: Motif qui a été supprimé.
    
    Raises:
        HTTPException:
            - 404 si le motif n'est pas trouvé
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas la permission DELETE_MOTIF
            - 400 en cas d'erreur lors de la suppression
    """
    return motif_service.delete_motif(db=db, motif_id=motif_id)

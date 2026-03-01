from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.decorators.v1.disable_route import disable_route
from app.decorators.v1.permissions import require_permissions
from app.services.v1 import gallery_service 
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.schemas.v1 import gallery as gallery_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/galleries")


@router.post("/", response_model=gallery_schemas.Gallery)
@disable_route()
def create_new_gallery(
    gallery: gallery_schemas.GalleryInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Crée une nouvelle galerie média.
    
    Cette fonction permet d'ajouter des galeries pour organiser les médias.
    La route est désactivée par défaut (@disable_route).
    
    Args:
        gallery (GalleryInput): Données contenant :
            - title (str): Titre de la galerie
            - description (str, optional): Description
            - onlive (bool): Si la galerie est publiée
            - status (str): Statut de publication
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        Gallery: La galerie créée avec son ID.
    
    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Route désactivée
    """
    return gallery_service.create_gallery(db=db, gallery=gallery)


@router.get("/", response_model=list[gallery_schemas.Gallery])
@disable_route()
def read_galleries(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère la liste des galeries avec pagination.
    
    Retourne toutes les galeries enregistrées.
    La route est désactivée par défaut (@disable_route).
    
    Args:
        skip (int, optional): Nombre d'enregistrements à sauter.
        limit (int, optional): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        List[Gallery]: Liste paginée des galeries.
    
    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Route désactivée
    """
    galleries = gallery_service.get_galleries(db=db, skip=skip, limit=limit)
    return galleries


@router.get("/search", response_model=list[gallery_schemas.Gallery])
@disable_route()
def search_galleries(
    search_gallery: gallery_schemas.SearchGalleriesInput,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Recherche des galeries selon des critères.
    
    Permet de filtrer les galeries par statut, titre, etc.
    La route est désactivée par défaut (@disable_route).
    
    Args:
        search_gallery (SearchGalleriesInput): Critères contenant :
            - status (str, optional): Statut de publication
            - title (str, optional): Titre ou partie du titre
            - onlive (bool, optional): Si publiée ou non
        skip (int, optional): Pagination - nombre à sauter.
        limit (int, optional): Pagination - nombre maximum à retourner.
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        List[Gallery]: Liste des galeries correspondantes.
    
    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Route désactivée
    """
    galleries = gallery_service.search_galleries(db=db, search_gallery=search_gallery, skip=skip, limit=limit)
    return galleries


@router.get("/{gallery_id}", response_model=gallery_schemas.Gallery)
@disable_route()
def read_gallery(
    gallery_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère une galerie spécifique par son ID.
    
    Donne accès aux détails complets d'une galerie.
    La route est désactivée par défaut (@disable_route).
    
    Args:
        gallery_id (int): ID unique de la galerie.
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        Gallery: La galerie demandée avec tous ses médias.
    
    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Route désactivée
            - 404: Galerie introuvable
    """
    return gallery_service.get_gallery(db=db, gallery_id=gallery_id)


@router.put("/{gallery_id}", response_model=gallery_schemas.Gallery)
@disable_route()
def update_gallery(
    gallery_id: int,
    gallery: gallery_schemas.GalleryInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Met à jour une galerie existante.
    
    Permet de modifier les informations d'une galerie.
    La route est désactivée par défaut (@disable_route).
    
    Args:
        gallery_id (int): ID de la galerie à modifier.
        gallery (GalleryInput): Nouvelles données.
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        Gallery: La galerie mise à jour.
    
    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Route désactivée
            - 404: Galerie introuvable
    """
    return gallery_service.update_gallery(db=db, gallery_id=gallery_id, gallery=gallery)


@router.delete("/{gallery_id}")
@disable_route()
def delete_gallery(
    gallery_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Supprime définitivement une galerie média.
    
    Cette action est irréversible et supprime tous les médias associés.
    La route est désactivée par défaut (@disable_route).
    
    Args:
        gallery_id (int): ID unique de la galerie à supprimer.
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        dict: Confirmation avec status_code 204.
    
    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Route désactivée
            - 404: Galerie introuvable
            - 409: Si des médias sont encore liés à la galerie
    """
    return gallery_service.delete_gallery(db=db, gallery_id=gallery_id)

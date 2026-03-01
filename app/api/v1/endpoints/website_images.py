from fastapi import APIRouter, Depends, Form, HTTPException, File, UploadFile, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.decorators.v1.permissions import require_permissions
from app.services.v1 import website_image_service
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.schemas.v1 import website_image as website_image_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.enums.permissions_enum import PermissionEnum
from app.models.v1.website_image import ContentStatus

router = APIRouter(prefix="/website_images")


@router.post("/", response_model=website_image_schemas.WebsiteImage)
@require_permissions([PermissionEnum.NOT_ALLOWED])
def create_new_website_image(
    title: Optional[str] = Form(None),
    sub_title: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    gallery_id: Optional[int] = Form(None),
    status: Optional[ContentStatus] = Form(ContentStatus.active),
    image_file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Créer une nouvelle image pour le site web.

    Cet endpoint permet d'uploader et d'enregistrer une image
    avec ses métadonnées associées. Nécessite NOT_ALLOWED.

    Args:
        title (Optional[str]): 
            Titre principal de l'image
        sub_title (Optional[str]): 
            Sous-titre optionnel
        description (Optional[str]): 
            Description détaillée
        gallery_id (Optional[int]): 
            ID de la galerie associée
        status (Optional[ContentStatus]): 
            Statut de publication (default: active)
        image_file (UploadFile): 
            Fichier image à uploader
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        WebsiteImage: 
            Objet contenant:
            - id (int): ID unique
            - file_path (str): Chemin du fichier
            - metadata (dict): Métadonnées extraites
            - created_at (datetime): Date de création

    Raises:
        HTTPException:
            - 400: Fichier ou données invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 413: Fichier trop volumineux
            - 415: Format d'image non supporté
            - 500: Erreur de traitement
    """
    return website_image_service.create_website_image(
        db=db,
        title=title,
        sub_title=sub_title,
        description=description,
        gallery_id=gallery_id,
        status=status,
        image_file=image_file
    )


@router.get("/", response_model=List[website_image_schemas.WebsiteImage])
# @require_permissions([PermissionEnum.READ_WEBSITE_IMAGES])
def read_website_images(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
):
    """
    Lister toutes les images du site web.

    Cet endpoint retourne toutes les images disponibles
    avec possibilité de pagination. Accessible sans authentification.

    Args:
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): 
            Nombre maximum d'enregistrements à retourner
        db (Session): 
            Session de base de données

    Returns:
        List[WebsiteImage]: 
            Liste des images contenant pour chacune:
            - id (int): ID unique
            - title (str): Titre de l'image
            - file_path (str): Chemin du fichier
            - status (ContentStatus): Statut de publication

    Raises:
        HTTPException:
            - 500: Erreur serveur interne
    """
    website_images = website_image_service.get_website_images(db=db, skip=skip, limit=limit)
    return website_images


@router.get("/search", response_model=List[website_image_schemas.WebsiteImage])
def search_website_images(
    search_website_image: website_image_schemas.SearchWebsiteImagesInput,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db)
):
    """
    Rechercher des images selon des critères.

    Cet endpoint permet de filtrer les images
    en fonction de différents paramètres de recherche.

    Args:
        search_website_image (SearchWebsiteImagesInput): 
            Critères contenant:
            - status (Optional[ContentStatus]): Statut de publication
            - gallery_id (Optional[int]): ID de galerie
            - date_range (Optional[DateRange]): Période de création
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): 
            Nombre maximum d'enregistrements à retourner
        db (Session): 
            Session de base de données

    Returns:
        List[WebsiteImage]: 
            Liste des images correspondantes contenant:
            - id (int): ID unique
            - title (str): Titre de l'image
            - status (ContentStatus): Statut de publication
            - created_at (datetime): Date de création

    Raises:
        HTTPException:
            - 400: Critères de recherche invalides
            - 500: Erreur serveur interne
    """
    website_images = website_image_service.search_website_images(
        db=db,
        search_website_image=search_website_image,
        skip=skip,
        limit=limit
    )
    return website_images


@router.get("/{website_image_id}", response_model=website_image_schemas.WebsiteImage)
def read_website_image(
    website_image_id: int,
    db: Session = Depends(get_db)
):
    """
    Récupérer une image spécifique du site web.

    Cet endpoint permet d'obtenir les détails complets d'une image
    en utilisant son identifiant unique.

    Args:
        website_image_id (int): 
            ID de l'image (>0)
        db (Session): 
            Session de base de données

    Returns:
        WebsiteImage: 
            Objet contenant:
            - id (int): ID unique
            - title (str): Titre de l'image
            - file_path (str): Chemin du fichier
            - status (ContentStatus): Statut de publication
            - created_at (datetime): Date de création

    Raises:
        HTTPException:
            - 404: Image non trouvée
            - 500: Erreur serveur interne
    """
    return website_image_service.get_website_image(db=db, website_image_id=website_image_id)


@router.put("/{website_image_id}", response_model=website_image_schemas.WebsiteImage)
@require_permissions([PermissionEnum.UPDATE_WEBSITE_IMAGE])
def update_website_image(
    website_image_id: int,
    title: Optional[str] = Form(None),
    sub_title: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    gallery_id: Optional[int] = Form(None),
    status: Optional[ContentStatus] = Form(ContentStatus.active),
    image_file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Mettre à jour une image existante du site web.

    Cet endpoint permet de modifier les métadonnées ou le fichier
    d'une image existante. Nécessite UPDATE_WEBSITE_IMAGE.

    Args:
        website_image_id (int): 
            ID de l'image à modifier (>0)
        title (Optional[str]): 
            Nouveau titre
        sub_title (Optional[str]): 
            Nouveau sous-titre
        description (Optional[str]): 
            Nouvelle description
        gallery_id (Optional[int]): 
            Nouvel ID de galerie
        status (Optional[ContentStatus]): 
            Nouveau statut
        image_file (Optional[UploadFile]): 
            Nouveau fichier image
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        WebsiteImage: 
            Image mise à jour contenant:
            - Toutes les nouvelles valeurs
            - updated_at (datetime): Date de modification
            - updated_by (int): ID du modificateur

    Raises:
        HTTPException:
            - 400: Données ou fichier invalides
            - 403: Permissions insuffisantes
            - 404: Image non trouvée
            - 413: Fichier trop volumineux
            - 415: Format d'image non supporté
            - 500: Erreur de traitement
    """
    return website_image_service.update_website_image(
        db=db,
        website_image_id=website_image_id,
        title=title,
        sub_title=sub_title,
        description=description,
        gallery_id=gallery_id,
        status=status,
        image_file=image_file
    )


@router.delete("/{website_image_id}")
@require_permissions([PermissionEnum.DELETE_WEBSITE_IMAGE])
def delete_website_image(
    website_image_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Supprimer définitivement une image du site web.

    Cet endpoint permet de supprimer une image existante
    et toutes ses métadonnées associées. Nécessite DELETE_WEBSITE_IMAGE.

    Args:
        website_image_id (int): 
            ID de l'image à supprimer (>0)
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        dict: 
            Message de confirmation contenant:
            - message (str): "Image supprimée avec succès"
            - website_image_id (int): ID de l'image supprimée
            - deleted_at (datetime): Date de suppression
            - deleted_by (int): ID de l'utilisateur

    Raises:
        HTTPException:
            - 403: Permissions insuffisantes
            - 404: Image non trouvée
            - 500: Erreur serveur interne
    """
    return website_image_service.delete_website_image(db=db, website_image_id=website_image_id)


@router.get("/download/{website_image_id}", response_model=website_image_schemas.WebsiteImage)
def download_website_image(
    website_image_id: int,
    db: Session = Depends(get_db)
):
    """
    Télécharger une image du site web.

    Cet endpoint permet de récupérer le fichier image
    ainsi que ses métadonnées associées.

    Args:
        website_image_id (int): 
            ID de l'image à télécharger (>0)
        db (Session): 
            Session de base de données

    Returns:
        WebsiteImage: 
            Objet contenant:
            - file_path (str): URL de téléchargement
            - metadata (dict): Métadonnées techniques
            - download_expires (datetime): Date d'expiration du lien

    Raises:
        HTTPException:
            - 404: Image non trouvée
            - 410: Lien expiré
            - 500: Erreur de génération du lien
    """
    db_website_image = website_image_service.download_website_image(db, website_image_id=website_image_id)
    return db_website_image

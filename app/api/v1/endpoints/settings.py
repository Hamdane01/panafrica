from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session
from app.decorators.v1.permissions import require_permissions
from app.services.v1 import setting_service
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.schemas.v1 import setting as setting_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/settings")


@router.post("/", response_model=setting_schemas.Setting)
@require_permissions([PermissionEnum.CREATE_SETTING])
def create_setting(
    setting: setting_schemas.SettingInput, 
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Créer un nouveau paramètre général dans le système.
    
    Cette fonction permet d'enregistrer les paramètres généraux de l'application
    (comme le nom de l'organisation, les coordonnées, les paramètres de session, etc.).
    
    Args:
        setting (SettingInput): Données du paramètre à créer contenant :
            - name (str): Nom de l'organisation
            - email (str): Email de contact
            - phone (str): Numéro de téléphone
            - address (str): Adresse physique
            - session_id (int): ID de la session active
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        Setting: L'objet Setting créé avec tous ses attributs.
    
    Raises:
        HTTPException:
            - 400: Si les données sont invalides ou incomplètes
            - 401: Si l'utilisateur n'est pas authentifié
            - 403: Si l'utilisateur n'a pas la permission CREATE_SETTING
            - 409: Si un paramètre existe déjà
    """
    return setting_service.create_setting(db=db, setting=setting)


@router.get("/", response_model=setting_schemas.Setting)
def read_setting(
    db: Session = Depends(get_db)
):
    """
    Récupérer les paramètres généraux de l'application.
    
    Cette fonction retourne les paramètres système enregistrés,
    utilisés pour configurer le comportement global de l'application.
    
    Args:
        db (Session): Session de base de données SQLAlchemy.
    
    Returns:
        Setting: L'objet Setting contenant tous les paramètres.
    
    Raises:
        HTTPException:
            - 404: Si aucun paramètre n'a été configuré
    """
    setting = setting_service.get_setting(db)
    return setting


@router.put("/", response_model=setting_schemas.Setting)
@require_permissions([PermissionEnum.UPDATE_SETTING])
def update_setting(
    setting: setting_schemas.SettingInput, 
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Mettre à jour les paramètres généraux de l'application.
    
    Cette fonction permet de modifier les paramètres système existants.
    Seuls les champs fournis dans l'objet SettingInput seront mis à jour.
    
    Args:
        setting (SettingInput): Données des paramètres à mettre à jour contenant :
            - name (str): Nouveau nom de l'organisation
            - email (str): Nouvel email de contact
            - phone (str): Nouveau numéro de téléphone
            - address (str): Nouvelle adresse physique
            - session_id (int): Nouvel ID de session active
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        Setting: L'objet Setting mis à jour avec les nouveaux attributs.
    
    Raises:
        HTTPException:
            - 400: Si les données sont invalides
            - 401: Si l'utilisateur n'est pas authentifié
            - 403: Si l'utilisateur n'a pas la permission UPDATE_SETTING
            - 404: Si aucun paramètre n'existe à mettre à jour
    """
    return setting_service.update_setting(db=db, setting=setting)


@router.post("/upload_logo", response_model=setting_schemas.Setting)
@require_permissions([PermissionEnum.UPDATE_SETTING])
def upload_logo(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Téléverser un nouveau logo pour l'organisation.
    
    Cette fonction gère l'upload d'un fichier image qui servira de logo
    pour l'application et les documents générés.
    
    Args:
        file (UploadFile): Fichier image à uploader (formats supportés: PNG, JPG, SVG).
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        Setting: L'objet Setting avec le chemin du nouveau logo.
    
    Raises:
        HTTPException:
            - 400: Si le fichier n'est pas une image valide
            - 401: Si l'utilisateur n'est pas authentifié
            - 403: Si l'utilisateur n'a pas la permission UPDATE_SETTING
            - 413: Si le fichier est trop volumineux (>5MB)
    """
    return setting_service.upload_logo(db=db, file=file)


@router.get("/logo/{file_name}", response_model=setting_schemas.Setting)
def get_logo(
    file_name: str,
    db: Session = Depends(get_db)
):
    """
    Récupérer le logo de l'organisation.
    
    Cette fonction retourne le fichier logo stocké dans le système
    ou une erreur si le fichier n'existe pas.
    
    Args:
        file_name (str): Nom du fichier logo à récupérer (avec extension).
        db (Session): Session de base de données SQLAlchemy.
    
    Returns:
        Setting: L'objet Setting contenant les données du logo.
    
    Raises:
        HTTPException:
            - 404: Si le fichier logo n'existe pas
    """
    return setting_service.get_logo(db=db, file_name=file_name)

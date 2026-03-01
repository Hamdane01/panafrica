from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.decorators.v1.permissions import require_permissions
from app.schemas.v1 import (
    notification_setting as notification_setting_schemas,
    notification_setting_user as notification_setting_user_schemas,
    user as user_schemas,
)
from app.services.v1 import notification_setting_service
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/notification_settings")


@router.get("/all", response_model=List[notification_setting_schemas.NotificationSetting])
@require_permissions([PermissionEnum.READ_NOTIFICATION_SETTING])
def read_notification_settings(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    Récupère tous les paramètres de notification disponibles dans le système.

    Cet endpoint permet de lister l'ensemble des configurations de notification
    définies dans l'application (types d'événements, canaux disponibles, etc.).
    Nécessite des permissions de lecture spécifiques.

    Args:
        db (Session): Session SQLAlchemy pour l'accès à la base de données.
        current_user (dict): Utilisateur authentifié contenant ses informations et permissions.

    Returns:
        List[NotificationSetting]: Liste complète des paramètres de notification configurés.

    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas la permission READ_NOTIFICATION_SETTING
    """
    return notification_setting_service.get_all_notification_settings(db)


@router.put("/", response_model=List[notification_setting_schemas.NotificationSetting])
@require_permissions([PermissionEnum.UPDATE_NOTIFICATION_SETTING])
def update_notification_settings(
    settings: List[notification_setting_schemas.NotificationSetting],
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    Met à jour les paramètres globaux de notification.

    Permet de modifier les configurations système des notifications
    (activer/désactiver des types d'événements, modifier les canaux par défaut, etc.).
    Nécessite des permissions d'administration élevées.

    Args:
        settings (List[NotificationSetting]): Liste des nouveaux paramètres à appliquer.
        db (Session): Session SQLAlchemy pour l'accès à la base de données.
        current_user (dict): Utilisateur authentifié contenant ses informations et permissions.

    Returns:
        List[NotificationSetting]: Liste des paramètres mis à jour avec leurs nouvelles valeurs.

    Raises:
        HTTPException:
            - 400 si les données fournies sont invalides
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas la permission UPDATE_NOTIFICATION_SETTING
            - 404 si un paramètre référencé n'existe pas
    """
    return notification_setting_service.update_notification_settings(
        db, current_user=current_user, settings=settings
    )


@router.get("/", response_model=List[notification_setting_user_schemas.NotificationSettingUser])
@require_permissions([PermissionEnum.READ_USER_NOTIFICATION_SETTING])
def read_user_notification_settings(
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupère les paramètres de notification personnalisés d'un utilisateur.

    Cet endpoint retourne les préférences de notification spécifiques à l'utilisateur
    authentifié (choix des canaux de réception, activation/désactivation par type d'événement).

    Args:
        db (Session): Session SQLAlchemy pour l'accès à la base de données.
        current_user (User): Utilisateur authentifié dont on veut les paramètres.

    Returns:
        List[NotificationSettingUser]: Liste des paramètres personnalisés de l'utilisateur.

    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas la permission READ_USER_NOTIFICATION_SETTING
    """
    return notification_setting_service.get_user_notification_settings(db, current_user=current_user)


@router.put("/update_user_notification_settings", response_model=List[notification_setting_user_schemas.NotificationSettingUser])
@require_permissions([PermissionEnum.UPDATE_USER_NOTIFICATION_SETTING])
def update_user_notification_settings(
    settings: List[notification_setting_user_schemas.NotificationSettingUser],
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    Met à jour les paramètres de notification personnalisés d'un utilisateur.

    Permet à un utilisateur de modifier ses préférences de notification
    (choix des canaux, activation par type d'événement, fréquence, etc.).

    Args:
        settings (List[NotificationSettingUser]): Nouveaux paramètres à appliquer.
        db (Session): Session SQLAlchemy pour l'accès à la base de données.
        current_user (dict): Utilisateur authentifié dont on modifie les paramètres.

    Returns:
        List[NotificationSettingUser]: Paramètres mis à jour avec leurs nouvelles valeurs.

    Raises:
        HTTPException:
            - 400 si les données fournies sont invalides
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas la permission UPDATE_USER_NOTIFICATION_SETTING
            - 404 si un paramètre référencé n'existe pas
    """
    return notification_setting_service.update_user_notification_settings(
        db, current_user=current_user, settings=settings
    )

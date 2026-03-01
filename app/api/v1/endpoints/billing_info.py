from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.decorators.v1.permissions import require_permissions
from app.services.v1 import billing_info_service
from app.utils.database import get_db
from app.schemas.v1 import user as user_schemas
from app.schemas.v1 import billing_info as billing_info_schemas
from app.utils.auth import get_current_user
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/billing")


@router.get("", response_model=billing_info_schemas.BillingInfo)
@require_permissions([PermissionEnum.READ_BILLING_INFO_SA])
def read_billing_info(
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupère les informations de facturation de l'utilisateur courant.

    Cette fonction retourne les données de facturation associées à l'utilisateur authentifié.
    Nécessite les permissions READ_BILLING_INFO_SA.

    Args:
        db (Session): Session SQLAlchemy injectée comme dépendance.
        current_user (User): Utilisateur authentifié extrait du token.

    Returns:
        BillingInfo: Les informations de facturation complètes.

    Raises:
        HTTPException: 
            - 404 si aucune information de facturation n'est trouvée
            - 403 si l'utilisateur n'a pas les permissions nécessaires
    """
    billing_info = billing_info_service.get_billing_info(db, user_id=current_user.id)
    if not billing_info:
        raise HTTPException(status_code=404, detail="Billing information not found")
    return billing_info


@router.post("", response_model=billing_info_schemas.BillingInfo)
@require_permissions([PermissionEnum.CREATE_USER_BILLING_INFO_SA])
def create_user_billing_info(
    billing_info: billing_info_schemas.BillingInfoInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Crée de nouvelles informations de facturation pour l'utilisateur authentifié.

    Cette fonction enregistre les données de facturation pour l'utilisateur courant.
    Nécessite les permissions CREATE_USER_BILLING_INFO_SA.

    Args:
        billing_info (BillingInfoInput): 
            - address (str): Adresse de facturation
            - city (str): Ville
            - country (str): Pays
            - postal_code (str): Code postal
            - tax_id (str, optional): Numéro d'identification fiscale
        db (Session): Session SQLAlchemy injectée comme dépendance.
        current_user (User): Utilisateur authentifié extrait du token.

    Returns:
        BillingInfo: Les informations de facturation nouvellement créées.

    Raises:
        HTTPException: 
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 400 si les données sont invalides
    """
    return billing_info_service.create_billing_info(
        db, billing_info=billing_info, user_id=current_user.id
    )


@router.put("", response_model=billing_info_schemas.BillingInfo)
@require_permissions([PermissionEnum.UPDATE_USER_BILLING_INFO_SA])
def update_user_billing_info(
    billing_info: billing_info_schemas.BillingInfoInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Met à jour les informations de facturation de l'utilisateur courant.

    Cette fonction modifie les données existantes de facturation pour l'utilisateur authentifié.
    Nécessite les permissions UPDATE_USER_BILLING_INFO_SA.

    Args:
        billing_info (BillingInfoInput): 
            - address (str): Nouvelle adresse de facturation
            - city (str): Nouvelle ville
            - country (str): Nouveau pays
            - postal_code (str): Nouveau code postal
            - tax_id (str, optional): Nouveau numéro d'identification fiscale
        db (Session): Session SQLAlchemy injectée comme dépendance.
        current_user (User): Utilisateur authentifié extrait du token.

    Returns:
        BillingInfo: Les informations de facturation mises à jour.

    Raises:
        HTTPException: 
            - 404 si aucune information de facturation n'est trouvée
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 400 si les données sont invalides
    """
    db_billing_info = billing_info_service.get_billing_info(db, user_id=current_user.id)
    if not db_billing_info:
        raise HTTPException(status_code=404, detail="Billing information not found")
    return billing_info_service.update_billing_info(
        db, billing_info_id=db_billing_info.id, update_data=billing_info
    )


@router.delete("/", response_model=billing_info_schemas.BillingInfo)
@require_permissions([PermissionEnum.DELETE_USER_BILLING_INFO_SA])
def delete_user_billing_info(
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Supprime les informations de facturation de l'utilisateur courant.

    Cette fonction efface définitivement les données de facturation associées à l'utilisateur.
    Nécessite les permissions DELETE_USER_BILLING_INFO_SA.

    Args:
        db (Session): Session SQLAlchemy injectée comme dépendance.
        current_user (User): Utilisateur authentifié extrait du token.

    Returns:
        BillingInfo: Les informations de facturation supprimées.

    Raises:
        HTTPException: 
            - 404 si aucune information de facturation n'est trouvée
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 500 en cas d'erreur lors de la suppression
    """
    db_billing_info = billing_info_service.get_billing_info(db, user_id=current_user.id)
    if not db_billing_info:
        raise HTTPException(status_code=404, detail="Billing information not found")
    return billing_info_service.delete_billing_info(db, billing_info_id=db_billing_info.id)

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.decorators.v1.permissions import require_permissions
from app.services.v1.permission_service import PermissionService
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.schemas.v1 import permission as permissions_group_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.enums.permissions_enum import PermissionEnum
from app.utils.security import get_info_token

router = APIRouter(prefix="/permissions")


@router.get("/category/{category_id}", response_model=List[permissions_group_schemas.PermissionsGroupOut])
@require_permissions([PermissionEnum.READ_ROLE])
def get_permissions_by_category(
    category_id: str,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les groupes de permissions d'une catégorie spécifique.

    Cet endpoint retourne tous les groupes de permissions ainsi que les permissions individuelles
    associées à une catégorie donnée. Utile pour la gestion fine des droits d'accès.
    Nécessite la permission READ_ROLE.

    Args:
        category_id (str): ID de la catégorie de permissions.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié effectuant la requête.

    Returns:
        List[PermissionsGroupOut]: Liste structurée contenant :
            - id: Identifiant du groupe
            - name: Nom du groupe
            - description: Description du groupe
            - permissions: Liste des permissions du groupe

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si la catégorie n'existe pas
    """
    groups = PermissionService.get_permission_by_category(db, category_id=category_id)
    # Uncomment the following lines if you want to raise an exception when no permissions are found
    # if not groups:
    #     raise HTTPException(status_code=404, detail="No permissions found for this category")
    return groups


@router.get("/groups", response_model=List[permissions_group_schemas.PermissionsGroupOut])
@require_permissions([PermissionEnum.READ_ROLE])
def get_all_permissions_by_groupe(
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère tous les groupes de permissions avec leurs permissions associées.

    Retourne une structure hiérarchique complète de tous les groupes de permissions
    et des permissions individuelles qu'ils contiennent. Nécessite READ_ROLE.

    Args:
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié effectuant la requête.

    Returns:
        List[PermissionsGroupOut]: Structure hiérarchique complète avec :
            - Détails des groupes (id, nom, description)
            - Liste des permissions avec leurs métadonnées

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    groups = PermissionService.get_all_permission_by_groupe(db)
    return groups

@router.post("/has-permissions", response_model=bool)
def has_permissions(
    request: permissions_group_schemas.HasPermissionsRequest,
    db: Session = Depends(get_db),
    # current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Vérifie si un utilisateur possède certaines permissions.

    Cet endpoint permet de tester si un utilisateur (via son token) dispose
    des permissions spécifiées, avec option de logique OU/ET.

    Args:
        request (HasPermissionsRequest): Contient :
            - token: Token JWT de l'utilisateur
            - permission_ids: Liste des IDs de permissions à vérifier
            - _or: Booléen pour logique OU (True) ou ET (False)
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        bool: True si l'utilisateur a les permissions requises, False sinon.

    Raises:
        HTTPException:
            - 400 si le token ou les permissions sont invalides
            - 401 si le token est expiré ou invalide
    """
    payload = get_info_token(request.token)
    user_id: str = payload.get("sub")
    if not user_id:
        return False
    return PermissionService.has_permission(db, user_id=user_id, permission_ids=request.permission_ids, _or=request._or)

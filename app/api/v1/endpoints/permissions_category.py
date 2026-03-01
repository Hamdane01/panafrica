from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.decorators.v1.permissions import require_permissions
from app.schemas.v1.permissions_category import PermissionsCategoryOut
from app.schemas.v1 import user as user_schemas
from app.services.v1.permissions_category_service import PermissionsCategoryService
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/permissions_category")

@router.get("/", response_model=List[PermissionsCategoryOut])
@require_permissions([PermissionEnum.READ_ROLE])
def get_all(db: Session = Depends(get_db), current_user: user_schemas.User = Depends(get_current_user)):
    """
    Récupère toutes les catégories de permissions du système.

    Cet endpoint permet de lister l'ensemble des catégories de permissions disponibles,
    utilisées pour organiser les différentes permissions dans l'interface d'administration.
    Nécessite la permission READ_ROLE.

    Args:
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Utilisateur authentifié effectuant la requête.

    Returns:
        List[PermissionsCategoryOut]: Liste des catégories avec leurs métadonnées complètes,
            incluant typiquement :
            - id: Identifiant unique
            - name: Nom de la catégorie
            - description: Explication de son usage
            - permissions: Liste des permissions associées

    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas la permission READ_ROLE
    """
    permissionsCategories = PermissionsCategoryService.get_all(db)
    return permissionsCategories
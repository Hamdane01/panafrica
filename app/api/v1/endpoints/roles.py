from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from app.decorators.v1.permissions import require_permissions
from app.models.v1.user import User
from app.services.v1.role_service import RoleService
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.schemas.v1 import role as role_schemas
from app.schemas.v1 import user as user_schemas
from app.schemas.v1.user import UserOut
from app.utils.enums.permissions_enum import PermissionEnum  # Assuming you have a UserOut schema

router = APIRouter(prefix="/roles")
#admin
@router.post("/", response_model=role_schemas.RoleOut)
@require_permissions([PermissionEnum.CREATE_ROLE])
def create_role(
    role_data: role_schemas.RoleInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
  ):
    """
    Crée un nouveau rôle dans le système.

    Cette fonction permet à un administrateur de créer un nouveau rôle avec des permissions spécifiques.
    Le rôle peut ensuite être assigné à des utilisateurs pour leur donner accès à certaines fonctionnalités.

    Args:
        role_data (RoleInput): Contient les informations du rôle à créer :
            - name: Nom du rôle (unique)
            - description: Description du rôle
            - is_active: Si le rôle est actif
            - is_default: Si c'est un rôle par défaut
            - permission_ids: Liste des IDs de permissions associées
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Administrateur authentifié effectuant la création.

    Returns:
        RoleOut: Rôle créé avec tous ses détails et permissions.

    Raises:
        HTTPException:
            - 400 si les données sont invalides ou incomplètes
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 409 si un rôle avec ce nom existe déjà
    """
    return RoleService.create_role(db=db, role_data=role_data)

@router.get("/", response_model=List[role_schemas.RoleOut])
@require_permissions([PermissionEnum.READ_ROLE])
def read_roles(
    skip: Optional[int] = Query(0, description="Number of records to skip"),
    limit: Optional[int] = Query(10, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupère la liste des rôles avec pagination.

    Cette fonction retourne tous les rôles existants dans le système, avec possibilité
    de pagination pour gérer les grands volumes de données.

    Args:
        skip (Optional[int]): Nombre d'enregistrements à sauter (défaut: 0).
        limit (Optional[int]): Nombre maximum d'enregistrements à retourner (défaut: 10).
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Utilisateur authentifié effectuant la requête.

    Returns:
        List[RoleOut]: Liste des rôles avec leurs détails et permissions.

    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
    """
    roles = RoleService.get_roles(db, skip=skip, limit=limit)
    return roles
  
@router.get("/search", response_model=List[role_schemas.RoleOut])
@require_permissions([PermissionEnum.READ_ROLE])
def search_roles(
    skip: Optional[int] = Query(0, description="Number of records to skip"),
    limit: Optional[int] = Query(100, description="Maximum number of records to retrieve"),
    search: Optional[str] = Query(None, description="Search term to filter roles by name or description"),
    sort_by: str = Query("created_at", description="Field to sort by"),
    sort_desc: bool = Query(True, description="If true, sort in descending order"),
    active: Optional[bool] = Query(None, description="Filter roles by active status (True, False, or leave empty for all)"),
    is_default: Optional[bool] = Query(None, description="Filter roles by default status (True, False, or leave empty for all)"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Effectue une recherche avancée parmi les rôles avec filtres et tri.

    Cette fonction permet de rechercher des rôles selon divers critères :
    - Filtrage par texte (nom ou description)
    - Filtrage par statut (actif/inactif)
    - Filtrage par rôle par défaut
    - Tri personnalisable
    - Pagination des résultats

    Args:
        skip (Optional[int]): Nombre d'enregistrements à sauter (défaut: 0).
        limit (Optional[int]): Nombre maximum d'enregistrements (défaut: 100).
        search (Optional[str]): Terme de recherche pour filtrer par nom/description.
        sort_by (str): Champ de tri (défaut: 'created_at').
        sort_desc (bool): Si True, tri décroissant (défaut: True).
        active (Optional[bool]): Filtre par statut actif/inactif.
        is_default (Optional[bool]): Filtre par rôle par défaut.
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Utilisateur authentifié effectuant la requête.

    Returns:
        List[RoleOut]: Liste des rôles correspondant aux critères.

    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 400 si les paramètres de tri/filtre sont invalides
    """
    return RoleService.search(
        db=db,
        skip=skip,
        limit=limit,
        search=search,
        sort_by=sort_by,
        sort_desc=sort_desc,
        active=active,
        is_default=is_default
    )

@router.get("/active_roles", response_model=List[role_schemas.RoleMinOut])
@require_permissions([PermissionEnum.READ_ROLE])
def read_active_roles(
    skip: Optional[int] = Query(0, description="Number of records to skip"),
    limit: Optional[int] = Query(10, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupère la liste des rôles actifs avec pagination.

    Cette fonction retourne uniquement les rôles marqués comme actifs dans le système,
    avec une version simplifiée des informations (RoleMinOut).

    Args:
        skip (Optional[int]): Nombre d'enregistrements à sauter (défaut: 0).
        limit (Optional[int]): Nombre maximum d'enregistrements (défaut: 10).
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Utilisateur authentifié effectuant la requête.

    Returns:
        List[RoleMinOut]: Liste simplifiée des rôles actifs.

    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
    """
    roles = RoleService.get_active_roles(db, skip=skip, limit=limit)
    return roles

@router.get("/deactivated_roles", response_model=List[role_schemas.RoleOut])
@require_permissions([PermissionEnum.READ_ROLE])
def read_deactivated_roles(
    skip: Optional[int] = Query(0, description="Number of records to skip"),
    limit: Optional[int] = Query(10, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupère la liste des rôles désactivés avec pagination.

    Cette fonction retourne uniquement les rôles marqués comme inactifs dans le système.
    Les rôles désactivés ne peuvent pas être assignés à de nouveaux utilisateurs.

    Args:
        skip (Optional[int]): Nombre d'enregistrements à sauter (défaut: 0).
        limit (Optional[int]): Nombre maximum d'enregistrements (défaut: 10).
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Utilisateur authentifié effectuant la requête.

    Returns:
        List[RoleOut]: Liste des rôles désactivés avec leurs détails.

    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
    """
    roles = RoleService.get_deactivated_roles(db, skip=skip, limit=limit)
    return roles

@router.get("/{role_id}", response_model=role_schemas.RoleOut)
@require_permissions([PermissionEnum.READ_ROLE])
def read_role(
    role_id: int, 
    db: Session = Depends(get_db), 
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les détails d'un rôle spécifique par son ID.

    Cette fonction retourne toutes les informations d'un rôle particulier,
    y compris ses permissions associées et son statut.

    Args:
        role_id (int): ID unique du rôle à récupérer.
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Utilisateur authentifié effectuant la requête.

    Returns:
        RoleOut: Détails complets du rôle demandé.

    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 404 si le rôle n'existe pas
    """
    db_role = RoleService.get_role(db, role_id=role_id)
    return db_role

@router.put("/{role_id}", response_model=role_schemas.RoleOut)
@require_permissions([PermissionEnum.UPDATE_ROLE])
def update_role(
    role_id: int, 
    role_data: role_schemas.RoleInput, 
    db: Session = Depends(get_db), 
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Met à jour les informations d'un rôle existant.

    Cette fonction permet de modifier les propriétés d'un rôle (nom, description, statut)
    ainsi que ses permissions associées.

    Args:
        role_id (int): ID unique du rôle à modifier.
        role_data (RoleInput): Nouvelles données du rôle contenant :
            - name: Nouveau nom du rôle
            - description: Nouvelle description
            - is_active: Nouveau statut actif/inactif
            - is_default: Si c'est un rôle par défaut
            - permission_ids: Nouvelles permissions associées
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Administrateur authentifié effectuant la modification.

    Returns:
        RoleOut: Rôle mis à jour avec ses nouvelles propriétés.

    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 404 si le rôle n'existe pas
            - 409 si le nouveau nom est déjà utilisé
    """
    return RoleService.update_role(db=db, role_id=role_id, role_data=role_data)

@router.delete("/{role_id}")
@require_permissions([PermissionEnum.DELETE_ROLE])
def delete_role(
    role_id: int, 
    db: Session = Depends(get_db), 
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Supprime un rôle du système (soft delete).

    Cette fonction effectue une suppression logique en marquant le rôle comme inactif
    plutôt que de le supprimer définitivement de la base de données. Le rôle ne peut
    être supprimé que s'il n'est plus assigné à aucun utilisateur.

    Args:
        role_id (int): ID unique du rôle à supprimer.
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Administrateur authentifié effectuant la suppression.

    Returns:
        dict: Confirmation de la suppression avec format :
            {"message": "Rôle supprimé avec succès", "role_id": id}

    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 404 si le rôle n'existe pas
            - 409 si le rôle est encore assigné à des utilisateurs
    """
    return RoleService.delete_role(db=db, role_id=role_id)

@router.get("/activate/{role_id}", response_model=role_schemas.RoleOut)
@require_permissions([PermissionEnum.UPDATE_ROLE])
def activate_role(
    role_id: int, 
    db: Session = Depends(get_db), 
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Réactive un rôle précédemment désactivé.

    Cette fonction permet de remettre en service un rôle qui avait été marqué
    comme inactif, le rendant à nouveau disponible pour attribution aux utilisateurs.

    Args:
        role_id (int): ID unique du rôle à réactiver.
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Administrateur authentifié effectuant l'action.

    Returns:
        RoleOut: Rôle réactivé avec son nouveau statut.

    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 404 si le rôle n'existe pas
    """
    return RoleService.activate_role(db=db, role_id=role_id)

@router.get("/disactivate/{role_id}", response_model=role_schemas.RoleOut)
@require_permissions([PermissionEnum.UPDATE_ROLE])
def disactivate_role(
    role_id: int, 
    db: Session = Depends(get_db), 
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Désactive un rôle actif.

    Cette fonction marque un rôle comme inactif, empêchant son attribution
    à de nouveaux utilisateurs tout en conservant les attributions existantes.

    Args:
        role_id (int): ID unique du rôle à désactiver.
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Administrateur authentifié effectuant l'action.

    Returns:
        RoleOut: Rôle désactivé avec son nouveau statut.

    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 404 si le rôle n'existe pas
    """
    return RoleService.deactivate_role(db=db, role_id=role_id)

@router.post("/update_role_permissions/{role_id}", response_model=role_schemas.RoleOut)
@require_permissions([PermissionEnum.UPDATE_ROLE])
def update_role_permissions(
    role_id:int,
    permissions_input: role_schemas.RolePermissionsIdsInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Met à jour les permissions associées à un rôle.

    Cette fonction permet de modifier la liste des permissions accordées à un rôle,
    ce qui affecte les droits de tous les utilisateurs ayant ce rôle.

    Args:
        role_id (int): ID unique du rôle à modifier.
        permissions_input (RolePermissionsIdsInput): Contient :
            - permission_ids: Nouvelle liste des IDs de permissions
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Administrateur authentifié effectuant la modification.

    Returns:
        RoleOut: Rôle mis à jour avec sa nouvelle liste de permissions.

    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 404 si le rôle ou une permission n'existe pas
    """
    return RoleService.update_role_permissions(db=db, role_id=role_id, permissions_input=permissions_input)

# Additional endpoints for the missing services:

@router.get("/by_category/{category_permission_id}", response_model=List[role_schemas.RoleOut])
@require_permissions([PermissionEnum.READ_ROLE])
def read_roles_by_category(
    category_permission_id: str,
    skip: Optional[int] = Query(0, description="Number of records to skip"),
    limit: Optional[int] = Query(10, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les rôles filtrés par catégorie de permission.

    Cette fonction retourne tous les rôles associés à une catégorie de permission spécifique,
    avec possibilité de pagination des résultats.

    Args:
        category_permission_id (str): ID de la catégorie de permission pour filtrer les rôles.
        skip (Optional[int]): Nombre d'enregistrements à sauter (défaut: 0).
        limit (Optional[int]): Nombre maximum d'enregistrements (défaut: 10).
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Utilisateur authentifié effectuant la requête.

    Returns:
        List[RoleOut]: Liste des rôles associés à la catégorie de permission.

    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 404 si la catégorie de permission n'existe pas
    """
    roles = RoleService.get_roles_by_category_permission_id(
        db, skip=skip, limit=limit, category_permission_id=category_permission_id
    )
    return roles

@router.get("/users/{role_id}", response_model=List[UserOut])
@require_permissions([PermissionEnum.READ_ROLE])
def read_users_by_role(
    role_id: int,
    skip: Optional[int] = Query(0, description="Number of records to skip"),
    limit: Optional[int] = Query(10, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les utilisateurs associés à un rôle spécifique.

    Cette fonction retourne la liste paginée des utilisateurs ayant le rôle demandé,
    avec leurs informations de base.

    Args:
        role_id (int): ID unique du rôle pour filtrer les utilisateurs.
        skip (Optional[int]): Nombre d'enregistrements à sauter (défaut: 0).
        limit (Optional[int]): Nombre maximum d'enregistrements (défaut: 10).
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Utilisateur authentifié effectuant la requête.

    Returns:
        List[UserOut]: Liste des utilisateurs ayant le rôle spécifié.

    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 404 si le rôle n'existe pas
    """
    users = RoleService.get_users_by_role_id(db, role_id=role_id, skip=skip, limit=limit)
    return users

@router.get("/all_users/{role_id}", response_model=List[UserOut])
@require_permissions([PermissionEnum.READ_ROLE])
def read_all_users_by_role(
    role_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupérer tous les utilisateurs associés à un rôle spécifique.

    Ce endpoint permet de lister tous les utilisateurs ayant un rôle particulier dans le système.
    Utile pour la gestion des permissions et l'audit des droits d'accès.

    Args:
        role_id (int): ID du rôle à rechercher.
        db (Session): Session de base de données SQLAlchemy injectée.
        current_user (User): Utilisateur actuellement authentifié.

    Returns:
        List[UserOut]: Liste des utilisateurs sous forme de schéma UserOut.

    Raises:
        HTTPException: 
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas la permission READ_ROLE
            - 404 si le rôle spécifié n'existe pas
    """
    users = RoleService.get_all_users_by_role_id(db, role_id=role_id)
    return users
  
@router.get("/set_default/{role_id}", response_model=role_schemas.RoleOut)
@require_permissions([PermissionEnum.UPDATE_ROLE])
def set_default_role(
    role_id: int, 
    db: Session = Depends(get_db), 
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Définit un rôle comme rôle par défaut pour les nouveaux utilisateurs.

    Cette fonction permet de marquer un rôle comme étant attribué par défaut
    à tous les nouveaux utilisateurs créés dans le système.

    Args:
        role_id (int): ID unique du rôle à définir comme rôle par défaut.
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Administrateur authentifié effectuant l'action.

    Returns:
        RoleOut: Rôle défini comme rôle par défaut.

    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 404 si le rôle n'existe pas
    """
    return RoleService.set_default_role(db, role_id=role_id)

@router.get("/migrate_users/{old_role_id}/{new_role_id}", response_model=List[role_schemas.UserOut])
@require_permissions([PermissionEnum.UPDATE_ROLE])
def migrate_users(
    old_role_id: int, 
    new_role_id: int, 
    db: Session = Depends(get_db), 
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Migre les utilisateurs d'un rôle vers un autre rôle.

    Cette fonction permet de transférer tous les utilisateurs ayant un rôle spécifique
    vers un nouveau rôle, en une seule opération.

    Args:
        old_role_id (int): ID du rôle source (à remplacer).
        new_role_id (int): ID du rôle destination (à assigner).
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Administrateur authentifié effectuant la migration.

    Returns:
        List[UserOut]: Liste des utilisateurs migrés avec leur nouveau rôle.

    Raises:
        HTTPException:
            - 400 si les IDs de rôle sont identiques
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 404 si un des rôles n'existe pas
    """
    return RoleService.migrate_users(db, old_role_id=old_role_id, new_role_id=new_role_id)

@router.get("/get_all_min/", response_model=List[role_schemas.RoleMinOut])
@require_permissions([
    PermissionEnum.READ_ROLE,
    PermissionEnum.SEND_NOTIFICATION
], _or=True)
def get_all_min(
    db: Session = Depends(get_db), 
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Endpoint to get all roles with minimal information.
    - **Output**: Returns a list of roles as instances of RoleMinOut schema.
    """
    return RoleService.get_all_roles(db)
  
@router.get("/unassign_role_from_user/{user_id}/{role_id}", response_model=role_schemas.UserOut)
@require_permissions([PermissionEnum.UPDATE_ROLE])
def unassign_role_from_user(
    user_id: int, 
    role_id: int, 
    db: Session = Depends(get_db), 
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Retire un rôle spécifique à un utilisateur.

    Cette fonction supprime l'association entre un utilisateur et un rôle,
    révoquant ainsi les permissions associées à ce rôle.

    Args:
        user_id (int): ID de l'utilisateur à modifier.
        role_id (int): ID du rôle à retirer.
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Administrateur authentifié effectuant l'action.

    Returns:
        UserOut: Utilisateur mis à jour avec ses rôles actuels.

    Raises:
        HTTPException:
            - 400 si l'utilisateur n'avait pas ce rôle
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 404 si l'utilisateur ou le rôle n'existe pas
    """
    return RoleService.unassign_role_from_user(db, user_id=user_id, role_id=role_id)

@router.get("/assign_role_to_user/{user_id}/{role_id}", response_model=role_schemas.UserOut)
@require_permissions([PermissionEnum.UPDATE_ROLE])
def assign_role_to_user(
    user_id: int, 
    role_id: int, 
    db: Session = Depends(get_db), 
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Assigner un rôle spécifique à un utilisateur.

    Cette fonction crée une association entre un utilisateur et un rôle,
    accordant ainsi les permissions associées à ce rôle.

    Args:
        user_id (int): ID de l'utilisateur à modifier.
        role_id (int): ID du rôle à assigner.
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Administrateur authentifié effectuant l'action.

    Returns:
        UserOut: Utilisateur mis à jour avec ses nouveaux rôles.

    Raises:
        HTTPException:
            - 400 si l'utilisateur avait déjà ce rôle
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 404 si l'utilisateur ou le rôle n'existe pas
    """
    return RoleService.assign_role_to_user(db, user_id=user_id, role_id=role_id)
  
@router.post("/assign_role_to_users/{role_id}", response_model=List[role_schemas.UserOut])
@require_permissions([PermissionEnum.UPDATE_ROLE])
def assign_role_to_users(
    data: role_schemas.RoleUserIdsInput, 
    role_id: int, 
    db: Session = Depends(get_db), 
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Assigner un rôle à plusieurs utilisateurs en une seule opération.

    Cette fonction permet d'attribuer un même rôle à une liste d'utilisateurs,
    optimisant les opérations de gestion des permissions.

    Args:
        data (RoleUserIdsInput): Contient la liste des IDs utilisateur à modifier.
        role_id (int): ID du rôle à assigner.
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Administrateur authentifié effectuant l'action.

    Returns:
        List[UserOut]: Liste des utilisateurs mis à jour avec leurs nouveaux rôles.

    Raises:
        HTTPException:
            - 400 si des utilisateurs avaient déjà ce rôle
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 404 si le rôle ou un utilisateur n'existe pas
    """
    return RoleService.assign_role_to_users(db, user_ids=data.user_ids, role_id=role_id)

@router.post("/unassign_role_from_users/{role_id}", response_model=List[role_schemas.UserOut])
@require_permissions([PermissionEnum.UPDATE_ROLE])
def unassign_role_from_users(
    data: role_schemas.RoleUserIdsInput, 
    role_id: int, db: Session = Depends(get_db), 
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Retirer un rôle à plusieurs utilisateurs en une seule opération.

    Cette fonction permet de supprimer un même rôle pour une liste d'utilisateurs,
    optimisant les opérations de gestion des permissions.

    Args:
        data (RoleUserIdsInput): Contient la liste des IDs utilisateur à modifier.
        role_id (int): ID du rôle à retirer.
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Administrateur authentifié effectuant l'action.

    Returns:
        List[UserOut]: Liste des utilisateurs mis à jour avec leurs rôles actuels.

    Raises:
        HTTPException:
            - 400 si des utilisateurs n'avaient pas ce rôle
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 404 si le rôle ou un utilisateur n'existe pas
    """
    return RoleService.unassign_role_from_users(db,  user_ids=data.user_ids, role_id=role_id)

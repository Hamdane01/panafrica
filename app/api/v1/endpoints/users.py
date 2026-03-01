from fastapi import (
    APIRouter,
    Depends,
    BackgroundTasks,
    File,
    UploadFile,
    Query,
)
from sqlalchemy.orm import Session
from app.decorators.v1.permissions import require_permissions
from app.services.v1 import user_service
from app.utils.database import get_db
from app.schemas.v1 import user as user_schemas
from app.schemas.v1 import role as role_schemas
from typing import List, Optional
from app.utils.auth import get_current_user
from app.utils.enums.permissions_enum import PermissionEnum
from app.models.v1.permissions_category import PermissionsCategory as PermissionsCategoryModel, PermissionsCategoryEnum


router = APIRouter(prefix="/users")
#all admin

@router.post("/", response_model=user_schemas.User)
@require_permissions([PermissionEnum.CREATE_ADMIN_USER])
def create_user(
    user: user_schemas.UserInput,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Créer un nouveau profil utilisateur.

    Cet endpoint permet d'enregistrer un nouvel utilisateur dans le système
    avec un rôle spécifique. Nécessite CREATE_ADMIN_USER.

    Args:
        user (UserInput): 
            Objet contenant:
            - first_name (str): Prénom
            - last_name (str): Nom
            - email (str): Email valide
            - phone (str): Numéro de téléphone
            - role_id (int): ID du rôle attribué
        background_tasks (BackgroundTasks): 
            Gestionnaire de tâches asynchrones
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        User: 
            Utilisateur créé contenant:
            - id (int): ID unique
            - email (str): Email
            - role (Role): Rôle attribué
            - created_at (datetime): Date de création

    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 409: Email déjà utilisé
            - 422: Erreur de validation
    """
    return user_service.create_user(db=db, user=user, background_tasks=background_tasks,current_user=current_user)


@router.post("/create_admin_user", response_model=user_schemas.User)
@require_permissions([PermissionEnum.CREATE_ADMIN_USER])
def create_admin_user(
    user: user_schemas.UserInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Créer un nouvel utilisateur administrateur.

    Cet endpoint permet d'enregistrer un administrateur système
    avec des privilèges étendus. Nécessite CREATE_ADMIN_USER.

    Args:
        user (UserInput): 
            Objet contenant:
            - first_name (str): Prénom
            - last_name (str): Nom
            - email (str): Email valide
            - role_id (int): ID du rôle admin
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        User: 
            Admin créé contenant:
            - id (int): ID unique
            - email (str): Email
            - role (Role): Rôle admin
            - permissions (List[str]): Permissions associées

    Raises:
        HTTPException:
            - 400: Données invalides
            - 403: Permissions insuffisantes
            - 409: Email déjà utilisé
            - 422: Rôle invalide
    """
    return user_service.create_user_by_permission_category(
        db=db, user=user, permission_category=PermissionsCategoryEnum.TLS_ADMIN,current_user=current_user
    )
    
@router.post("/create_scholarship_organization_user", response_model=user_schemas.User)
@require_permissions([PermissionEnum.CREATE_SCHOLARSHIP_ORGANIZATION_USER])
def create_scholarship_organization_user(
    user: user_schemas.UserInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Créer un nouvel utilisateur d'organisation de bourses.

    Cet endpoint permet d'enregistrer un utilisateur pour
    une organisation gérant des bourses. Nécessite CREATE_SCHOLARSHIP_ORGANIZATION_USER.

    Args:
        user (UserInput): 
            Objet contenant:
            - first_name (str): Prénom
            - last_name (str): Nom
            - email (str): Email valide
            - organization_id (int): ID de l'organisation
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        User: 
            Utilisateur créé contenant:
            - id (int): ID unique
            - email (str): Email
            - organization (Organization): Organisation liée
            - permissions (List[str]): Permissions spécifiques

    Raises:
        HTTPException:
            - 400: Données invalides
            - 403: Permissions insuffisantes
            - 404: Organisation non trouvée
            - 409: Email déjà utilisé
    """
    return user_service.create_user_by_permission_category(
        db=db, user=user, permission_category=PermissionsCategoryEnum.SCHOLARSHIP_ORGANIZATION,current_user=current_user
    )
    
@router.post("/create_ministry_user", response_model=user_schemas.User)
@require_permissions([PermissionEnum.CREATE_MINISTRY_USER])
def create_ministry_user(
    user: user_schemas.UserInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Créer un nouvel utilisateur ministériel.

    Cet endpoint permet d'enregistrer un utilisateur
    pour un ministère partenaire. Nécessite CREATE_MINISTRY_USER.

    Args:
        user (UserInput): 
            Objet contenant:
            - first_name (str): Prénom
            - last_name (str): Nom
            - email (str): Email valide
            - ministry_id (int): ID du ministère
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        User: 
            Utilisateur créé contenant:
            - id (int): ID unique
            - email (str): Email
            - ministry (Ministry): Ministère lié
            - access_level (str): Niveau d'accès ministériel

    Raises:
        HTTPException:
            - 400: Données invalides
            - 403: Permissions insuffisantes
            - 404: Ministère non trouvé
            - 409: Email déjà utilisé
    """
    return user_service.create_user_by_permission_category(
        db=db, user=user, permission_category=PermissionsCategoryEnum.MINISTRY,current_user=current_user
    )
    
@router.post("/create_embassy_user", response_model=user_schemas.User)
@require_permissions([PermissionEnum.CREATE_EMBASSY_USER])
def create_embassy_user(
    user: user_schemas.UserInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Créer un nouvel utilisateur d'ambassade.

    Cet endpoint permet d'enregistrer un utilisateur pour
    une ambassade partenaire. Nécessite CREATE_EMBASSY_USER.

    Args:
        user (UserInput): 
            Objet contenant:
            - first_name (str): Prénom
            - last_name (str): Nom
            - email (str): Email valide
            - embassy_id (int): ID de l'ambassade
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        User: 
            Utilisateur créé contenant:
            - id (int): ID unique
            - email (str): Email
            - embassy (Embassy): Ambassade liée
            - access_level (str): Niveau d'accès diplomatique

    Raises:
        HTTPException:
            - 400: Données invalides
            - 403: Permissions insuffisantes
            - 404: Ambassade non trouvée
            - 409: Email déjà utilisé
    """
    return user_service.create_user_by_permission_category(
        db=db, user=user, permission_category=PermissionsCategoryEnum.EMBASSY,current_user=current_user
    )
    
@router.post("/create_agent_user", response_model=user_schemas.User)
@require_permissions([PermissionEnum.CREATE_AGENT_USER])
def create_agent_user(
    user: user_schemas.UserInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Créer un nouvel utilisateur agent.

    Cet endpoint permet d'enregistrer un agent TLS
    avec des permissions spécifiques. Nécessite CREATE_AGENT_USER.

    Args:
        user (UserInput): 
            Objet contenant:
            - first_name (str): Prénom
            - last_name (str): Nom
            - email (str): Email valide
            - agent_code (str): Code agent unique
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        User: 
            Agent créé contenant:
            - id (int): ID unique
            - email (str): Email
            - agent_profile (AgentProfile): Profil agent
            - permissions (List[str]): Permissions spécifiques

    Raises:
        HTTPException:
            - 400: Données invalides
            - 403: Permissions insuffisantes
            - 409: Email ou code agent déjà utilisé
    """
    return user_service.create_user_by_permission_category(
        db=db, user=user, permission_category=PermissionsCategoryEnum.TLS_AGENT,current_user=current_user
    )

@router.post("/create_school_user", response_model=user_schemas.User)
@require_permissions([PermissionEnum.CREATE_SCHOOL_USER])
def create_school_user(
    user: user_schemas.SchoolUserInput,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Créer un nouvel utilisateur école avec son établissement.

    Cet endpoint permet d'enregistrer un utilisateur et son école
    en une seule opération. Nécessite CREATE_SCHOOL_USER.

    Args:
        user (SchoolUserInput): 
            Objet contenant:
            - first_name (str): Prénom
            - last_name (str): Nom
            - email (str): Email valide
            - phone (str): Téléphone
            - school_name (str): Nom de l'école
            - country_id (int): ID du pays
            - city_id (int): ID de la ville
        background_tasks (BackgroundTasks): 
            Gestionnaire de tâches asynchrones
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        User: 
            Utilisateur créé contenant:
            - id (int): ID unique
            - email (str): Email
            - school (School): École associée
            - access_level (str): Niveau d'accès scolaire

    Raises:
        HTTPException:
            - 400: Données invalides
            - 403: Permissions insuffisantes
            - 404: Pays ou ville non trouvé
            - 409: Email ou école déjà existante
            - 422: Validation des données échouée
    """
    return user_service.create_school_user(
        db=db, school_user=user, background_tasks=background_tasks,current_user=current_user
    )

@router.get("/", response_model=list[user_schemas.User])
@require_permissions([PermissionEnum.READ_ADMIN_USERS,PermissionEnum.READ_AGENT_USERS,PermissionEnum.READ_SCHOOL_USERS], _or=True, return_list=True)
def read_users(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
    possessed_required: List[PermissionEnum] = []
):
    """
    Lister tous les utilisateurs avec pagination.

    Cet endpoint retourne tous les utilisateurs du système
    avec possibilité de filtrage par permissions. Nécessite
    READ_ADMIN_USERS, READ_AGENT_USERS ou READ_SCHOOL_USERS.

    Args:
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): 
            Nombre maximum d'enregistrements à retourner
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié
        possessed_required (List[PermissionEnum]): 
            Permissions possédées pour le filtrage

    Returns:
        List[User]: 
            Liste des utilisateurs contenant pour chacun:
            - id (int): ID unique
            - email (str): Email
            - role (Role): Rôle associé
            - is_active (bool): Statut d'activation

    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 500: Erreur serveur interne
    """
    users = user_service.get_users(db, skip=skip, limit=limit)
    return users

@router.get("/active_users", response_model=list[user_schemas.User])
@require_permissions([PermissionEnum.READ_ADMIN_USERS,PermissionEnum.READ_AGENT_USERS,PermissionEnum.READ_SCHOOL_USERS], _or=True, return_list=True)
def read_active_users(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
    possessed_required: List[PermissionEnum] = []
):
    """
    Lister les utilisateurs actifs avec pagination.

    Cet endpoint retourne uniquement les utilisateurs actifs du système.
    Nécessite READ_ADMIN_USERS, READ_AGENT_USERS ou READ_SCHOOL_USERS.

    Args:
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): 
            Nombre maximum d'enregistrements à retourner
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié
        possessed_required (List[PermissionEnum]): 
            Permissions possédées pour le filtrage

    Returns:
        List[User]: 
            Liste des utilisateurs actifs contenant pour chacun:
            - id (int): ID unique
            - email (str): Email
            - last_login (datetime): Dernière connexion
            - login_count (int): Nombre de connexions

    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 500: Erreur serveur interne
    """
    users = user_service.get_active_users(db, skip=skip, limit=limit)
    return users

@router.get("/disable_users", response_model=list[user_schemas.User])
@require_permissions([PermissionEnum.READ_ADMIN_USERS, PermissionEnum.READ_AGENT_USERS, PermissionEnum.READ_SCHOOL_USERS], _or=True, return_list=True)
def read_disable_users(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
    possessed_required: List[PermissionEnum] = []
):
    """
    Lister les utilisateurs désactivés avec pagination.

    Cet endpoint retourne uniquement les utilisateurs désactivés du système.
    Nécessite READ_ADMIN_USERS, READ_AGENT_USERS ou READ_SCHOOL_USERS.

    Args:
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): 
            Nombre maximum d'enregistrements à retourner
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié
        possessed_required (List[PermissionEnum]): 
            Permissions possédées pour le filtrage

    Returns:
        List[User]: 
            Liste des utilisateurs désactivés contenant pour chacun:
            - id (int): ID unique
            - email (str): Email
            - disabled_at (datetime): Date de désactivation
            - disabled_by (int): ID de l'utilisateur ayant désactivé

    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 500: Erreur serveur interne
    """
    users = user_service.get_disable_users(db, skip=skip, limit=limit)
    return users

@router.get("/school_users", response_model=list[user_schemas.User])
@require_permissions([
    PermissionEnum.READ_SCHOOL_USERS,
    PermissionEnum.SEND_NOTIFICATION
], _or=True)
def read_school_users(
    search:Optional[str]='',
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Lister les utilisateurs des écoles avec pagination.

    Cet endpoint retourne les utilisateurs administrateurs d'écoles
    avec possibilité de recherche et pagination. Nécessite
    READ_SCHOOL_USERS ou SEND_NOTIFICATION.

    Args:
        search (Optional[str]): 
            Terme de recherche pour filtrer par nom/email
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): 
            Nombre maximum d'enregistrements à retourner
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        List[User]: 
            Liste des administrateurs d'écoles contenant pour chacun:
            - id (int): ID unique
            - email (str): Email
            - school (School): École associée
            - last_login (datetime): Dernière connexion

    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 500: Erreur serveur interne
    """
    users = user_service.get_users_by_permission_category(db, skip=skip, limit=limit,search=search, permission_category=PermissionsCategoryEnum.SCHOOL_ADMIN)
    return users

@router.get("/agent_users", response_model=list[user_schemas.User])
@require_permissions([
    PermissionEnum.READ_AGENT_USERS,
    PermissionEnum.SEND_NOTIFICATION
], _or=True)
def read_agent_users(
    search:Optional[str]='',
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Lister les utilisateurs agents TLS avec pagination.

    Cet endpoint retourne les agents TLS avec possibilité
    de recherche et pagination. Nécessite READ_AGENT_USERS
    ou SEND_NOTIFICATION.

    Args:
        search (Optional[str]): 
            Terme de recherche pour filtrer par nom/code agent
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): 
            Nombre maximum d'enregistrements à retourner
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        List[User]: 
            Liste des agents TLS contenant pour chacun:
            - id (int): ID unique
            - email (str): Email
            - agent_profile (AgentProfile): Profil agent
            - last_activity (datetime): Dernière activité

    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 500: Erreur serveur interne
    """
    users = user_service.get_users_by_permission_category(db, skip=skip, limit=limit,search=search, permission_category=PermissionsCategoryEnum.TLS_AGENT)
    return users

@router.get("/admin_users", response_model=list[user_schemas.User])
@require_permissions([
    PermissionEnum.READ_ADMIN_USERS,
    PermissionEnum.SEND_NOTIFICATION
], _or=True)
def read_admin_users(
    search:Optional[str]='',
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Lister les administrateurs système avec pagination.

    Cet endpoint retourne les administrateurs TLS avec possibilité
    de recherche et pagination. Nécessite READ_ADMIN_USERS
    ou SEND_NOTIFICATION.

    Args:
        search (Optional[str]): 
            Terme de recherche pour filtrer par nom/email
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): 
            Nombre maximum d'enregistrements à retourner
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        List[User]: 
            Liste des administrateurs contenant pour chacun:
            - id (int): ID unique
            - email (str): Email
            - role (Role): Rôle admin
            - permissions (List[str]): Permissions étendues

    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 500: Erreur serveur interne
    """
    users = user_service.get_users_by_permission_category(db, skip=skip, limit=limit,search=search, permission_category=PermissionsCategoryEnum.TLS_ADMIN)
    return users

@router.get("/scholarship_organization_users", response_model=list[user_schemas.User])
@require_permissions([
    PermissionEnum.READ_SCHOLARSHIP_ORGANIZATION_USERS,
    PermissionEnum.SEND_NOTIFICATION
], _or=True)
def read_scholarship_organization_users(
    search:Optional[str]='',
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Lister les utilisateurs des organisations de bourses avec pagination.

    Cet endpoint retourne les utilisateurs des organisations
    gérant des bourses. Nécessite READ_SCHOLARSHIP_ORGANIZATION_USERS
    ou SEND_NOTIFICATION.

    Args:
        search (Optional[str]): 
            Terme de recherche pour filtrer par nom/organisation
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): 
            Nombre maximum d'enregistrements à retourner
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        List[User]: 
            Liste des utilisateurs contenant pour chacun:
            - id (int): ID unique
            - email (str): Email
            - organization (Organization): Organisation liée
            - scholarship_access (List[str]): Accès aux bourses

    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 500: Erreur serveur interne
    """
    users = user_service.get_users_by_permission_category(db, skip=skip, limit=limit,search=search, permission_category=PermissionsCategoryEnum.SCHOLARSHIP_ORGANIZATION)
    return users

@router.get("/ministry_users", response_model=list[user_schemas.User])
@require_permissions([
    PermissionEnum.READ_MINISTRY_USERS,
    PermissionEnum.SEND_NOTIFICATION
], _or=True)
def read_ministry_users(
    search:Optional[str]='',
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Lister les utilisateurs ministériels avec pagination.

    Cet endpoint retourne les utilisateurs des ministères partenaires
    avec possibilité de recherche et pagination. Nécessite
    READ_MINISTRY_USERS ou SEND_NOTIFICATION.

    Args:
        search (Optional[str]): 
            Terme de recherche pour filtrer par nom/ministère
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): 
            Nombre maximum d'enregistrements à retourner
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        List[User]: 
            Liste des utilisateurs ministériels contenant pour chacun:
            - id (int): ID unique
            - email (str): Email
            - ministry (Ministry): Ministère associé
            - access_level (str): Niveau d'accès ministériel

    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 500: Erreur serveur interne
    """
    users = user_service.get_users_by_permission_category(db, skip=skip, limit=limit,search=search, permission_category=PermissionsCategoryEnum.MINISTRY)
    return users

@router.get("/embassy_users", response_model=list[user_schemas.User])
@require_permissions([
    PermissionEnum.READ_EMBASSY_USERS,
    PermissionEnum.SEND_NOTIFICATION
], _or=True)
def read_embassy_users(
    search:Optional[str]='',
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Lister les utilisateurs d'ambassades avec pagination.

    Cet endpoint retourne les utilisateurs diplomatiques
    avec possibilité de recherche et pagination. Nécessite
    READ_EMBASSY_USERS ou SEND_NOTIFICATION.

    Args:
        search (Optional[str]): 
            Terme de recherche pour filtrer par nom/ambassade
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): 
            Nombre maximum d'enregistrements à retourner
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        List[User]: 
            Liste des utilisateurs diplomatiques contenant pour chacun:
            - id (int): ID unique
            - email (str): Email
            - embassy (Embassy): Ambassade associée
            - diplomatic_level (str): Niveau diplomatique

    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 500: Erreur serveur interne
    """
    users = user_service.get_users_by_permission_category(db, skip=skip, limit=limit,search=search, permission_category=PermissionsCategoryEnum.EMBASSY)
    return users

@router.post("/search", response_model=list[user_schemas.User])
@require_permissions([PermissionEnum.READ_ADMIN_USERS, PermissionEnum.READ_AGENT_USERS, PermissionEnum.READ_SCHOOL_USERS], _or=True, return_list=True)
def search_users(
    search_user: user_schemas.SearchUsersInput,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
    possessed_required: List[PermissionEnum] = []
):
    """
    Rechercher des utilisateurs selon des critères avancés.

    Cet endpoint permet une recherche avancée parmi les utilisateurs
    avec filtres multiples. Nécessite READ_ADMIN_USERS, READ_AGENT_USERS
    ou READ_SCHOLARSHIP_ORGANIZATION_USERS.

    Args:
        search_user (SearchUsersInput): 
            Critères contenant:
            - name (Optional[str]): Nom à rechercher
            - email (Optional[str]): Email partiel
            - role_id (Optional[int]): ID du rôle
            - status (Optional[UserStatus]): Statut activé/désactivé
            - date_range (Optional[DateRange]): Période de création
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): 
            Nombre maximum d'enregistrements à retourner
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié
        possessed_required (List[PermissionEnum]): 
            Permissions pour filtrage supplémentaire

    Returns:
        List[User]: 
            Liste des utilisateurs correspondants contenant pour chacun:
            - id (int): ID unique
            - name (str): Nom complet
            - email (str): Email
            - role (Role): Rôle associé
            - created_at (datetime): Date de création

    Raises:
        HTTPException:
            - 400: Critères invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 500: Erreur serveur interne
    """
    return user_service.search_users(db, search_user=search_user, skip=skip, limit=limit)

@router.get("/{user_id}", response_model=user_schemas.User)
@require_permissions([PermissionEnum.READ_ADMIN_USERS, PermissionEnum.READ_AGENT_USERS, PermissionEnum.READ_SCHOOL_USERS], _or=True, return_list=True)
def read_user(
    user_id: int, 
    db: Session = Depends(get_db), 
    current_user: user_schemas.User = Depends(get_current_user),
    possessed_required: List[PermissionEnum] = []
):
    """
    Récupérer un utilisateur spécifique par son ID.

    Cet endpoint permet d'obtenir les détails complets d'un utilisateur
    en vérifiant les permissions nécessaires. Nécessite READ_ADMIN_USERS,
    READ_AGENT_USERS ou READ_SCHOOL_USERS.

    Args:
        user_id (int): 
            ID de l'utilisateur (>0)
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié
        possessed_required (List[PermissionEnum]): 
            Permissions pour accès conditionnel

    Returns:
        User: 
            Objet utilisateur contenant:
            - id (int): ID unique
            - first_name (str): Prénom
            - last_name (str): Nom
            - email (str): Email
            - role (Role): Rôle associé
            - created_at (datetime): Date de création

    Raises:
        HTTPException:
            - 403: Permissions insuffisantes
            - 404: Utilisateur non trouvé
            - 500: Erreur serveur interne
    """
    db_user = user_service.get_user(db, user_id=user_id)
    return db_user

@router.get("/get-by-school-id/{school_id}", response_model=user_schemas.User)
def read_user_by_school(school_id: int, db: Session = Depends(get_db)):
    """
    Récupérer l'utilisateur associé à une école.

    Cet endpoint permet d'obtenir l'administrateur principal
    d'une école spécifique en utilisant l'ID de l'école.

    Args:
        school_id (int): 
            ID de l'école (>0)
        db (Session): 
            Session de base de données

    Returns:
        User: 
            Administrateur de l'école contenant:
            - id (int): ID unique
            - first_name (str): Prénom
            - last_name (str): Nom
            - email (str): Email
            - school_id (int): ID de l'école associée

    Raises:
        HTTPException:
            - 404: École ou utilisateur non trouvé
            - 500: Erreur serveur interne
    """
    db_user = user_service.get_user_by_school(db, school_id=school_id)
    return db_user

@router.put("/{user_id}", response_model=user_schemas.User)
# @require_permissions([PermissionEnum.UPDATE_ADMIN_USER, PermissionEnum.UPDATE_AGENT_USER, PermissionEnum.UPDATE_SCHOOL_USER], _or=True, return_list=True)
def update_user(
    user_id: int, user: user_schemas.UserInput, db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
    possessed_required: List[PermissionEnum] = []
):
    """
    Mettre à jour le profil d'un utilisateur.

    Cet endpoint permet de modifier les informations principales
    d'un utilisateur existant. Les permissions sont actuellement désactivées.

    Args:
        user_id (int): 
            ID de l'utilisateur à modifier (>0)
        user (UserInput): 
            Nouvelles données contenant:
            - first_name (str): Nouveau prénom
            - last_name (str): Nouveau nom
            - email (str): Nouvel email
            - phone (str): Nouveau téléphone
            - role_id (int): Nouveau rôle
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié
        possessed_required (List[PermissionEnum]): 
            Permissions pour accès conditionnel

    Returns:
        User: 
            Utilisateur mis à jour contenant:
            - Toutes les nouvelles valeurs
            - updated_at (datetime): Date de modification
            - updated_by (int): ID du modificateur

    Raises:
        HTTPException:
            - 400: Données invalides
            - 403: Permissions insuffisantes (si activé)
            - 404: Utilisateur non trouvé
            - 409: Email déjà utilisé
            - 422: Erreur de validation
    """
    return user_service.update_user(db=db, user_id=user_id, user=user)

@router.put("/change_password/{user_id}", response_model=user_schemas.User)
# @require_permissions([PermissionEnum.CHANGE_USER_PASSWORD])
def change_user_password(
    user_id: int, user: user_schemas.UserPasswordInput, db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Modifier le mot de passe d'un utilisateur.

    Cet endpoint permet de changer le mot de passe d'un utilisateur
    après vérification de l'ancien mot de passe. Les permissions
    sont actuellement désactivées.

    Args:
        user_id (int): 
            ID de l'utilisateur (>0)
        user (UserPasswordInput): 
            Objet contenant:
            - old_password (str): Ancien mot de passe
            - new_password (str): Nouveau mot de passe
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        User: 
            Utilisateur avec mot de passe modifié contenant:
            - id (int): ID unique
            - password_changed_at (datetime): Date de modification

    Raises:
        HTTPException:
            - 400: Mot de passe invalide
            - 401: Ancien mot de passe incorrect
            - 403: Permissions insuffisantes (si activé)
            - 404: Utilisateur non trouvé
            - 422: Validation échouée
    """
    return user_service.change_user_password(db=db, user_id=user_id, user=user)

@router.delete("/{user_id}")
@require_permissions([PermissionEnum.DELETE_ADMIN_USER, PermissionEnum.DELETE_AGENT_USER,PermissionEnum.DELETE_SCHOOL_USER], _or=True, return_list=True)
def delete_user(
    user_id: int, 
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
    possessed_required: List[PermissionEnum] = []
):
    """
    Supprimer définitivement un utilisateur.

    Cet endpoint permet de supprimer un utilisateur et toutes
    ses données associées. Nécessite DELETE_ADMIN_USER,
    DELETE_AGENT_USER ou DELETE_SCHOOL_USER.

    Args:
        user_id (int): 
            ID de l'utilisateur à supprimer (>0)
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié
        possessed_required (List[PermissionEnum]): 
            Permissions pour accès conditionnel

    Returns:
        dict: 
            Message de confirmation contenant:
            - message (str): "Utilisateur supprimé avec succès"
            - user_id (int): ID de l'utilisateur supprimé
            - deleted_at (datetime): Date de suppression
            - deleted_by (int): ID de l'utilisateur ayant supprimé

    Raises:
        HTTPException:
            - 403: Permissions insuffisantes
            - 404: Utilisateur non trouvé
            - 500: Erreur serveur interne
    """
    return user_service.delete_user(db=db, user_id=user_id)

@router.get("/activate/{user_id}", response_model=user_schemas.User)
@require_permissions([PermissionEnum.UPDATE_ADMIN_USER, PermissionEnum.UPDATE_AGENT_USER, PermissionEnum.UPDATE_SCHOOL_USER], _or=True, return_list=True)
def activate_user(
    user_id: int, 
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
    possessed_required: List[PermissionEnum] = []
):
    """
    Activer un compte utilisateur.

    Cet endpoint permet de réactiver un compte utilisateur désactivé.
    Nécessite UPDATE_ADMIN_USER, UPDATE_AGENT_USER ou UPDATE_SCHOOL_USER.

    Args:
        user_id (int): 
            ID de l'utilisateur à activer (>0)
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié
        possessed_required (List[PermissionEnum]): 
            Permissions pour accès conditionnel

    Returns:
        User: 
            Utilisateur activé contenant:
            - id (int): ID unique
            - is_active (bool): True
            - activated_at (datetime): Date d'activation
            - activated_by (int): ID de l'activateur

    Raises:
        HTTPException:
            - 403: Permissions insuffisantes
            - 404: Utilisateur non trouvé
            - 409: Compte déjà actif
            - 500: Erreur serveur interne
    """
    return user_service.activate_user(db=db, user_id=user_id)

@router.get("/disactivate/{user_id}", response_model=user_schemas.User)
@require_permissions([PermissionEnum.UPDATE_ADMIN_USER, PermissionEnum.UPDATE_AGENT_USER, PermissionEnum.UPDATE_SCHOOL_USER], _or=True, return_list=True)
def disactivate_user(
    user_id: int, 
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
    possessed_required: List[PermissionEnum] = []
    ):
    """
    Désactiver un compte utilisateur.

    Cet endpoint permet de désactiver un compte utilisateur.
    Nécessite UPDATE_ADMIN_USER, UPDATE_AGENT_USER ou UPDATE_SCHOOL_USER.

    Args:
        user_id (int): 
            ID de l'utilisateur à désactiver (>0)
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié
        possessed_required (List[PermissionEnum]): 
            Permissions pour accès conditionnel

    Returns:
        User: 
            Utilisateur désactivé contenant:
            - id (int): ID unique
            - is_active (bool): False
            - deactivated_at (datetime): Date de désactivation
            - deactivated_by (int): ID du désactivateur

    Raises:
        HTTPException:
            - 403: Permissions insuffisantes
            - 404: Utilisateur non trouvé
            - 409: Compte déjà désactivé
            - 500: Erreur serveur interne
    """
    return user_service.disactivate_user(db=db, user_id=user_id)

@router.post("/upload_profile/{user_id}", response_model=user_schemas.User)
def upload_profile(
    user_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)
):
    """
    Uploader une photo de profil pour un utilisateur.

    Cet endpoint permet d'uploader une image comme photo de profil
    pour un utilisateur spécifique.

    Args:
        user_id (int): 
            ID de l'utilisateur (>0)
        file (UploadFile): 
            Fichier image à uploader (form-data)
            Formats supportés: JPG, PNG, GIF
            Taille max: 5MB
        db (Session): 
            Session de base de données

    Returns:
        User: 
            Utilisateur mis à jour contenant:
            - id (int): ID unique
            - profile_picture (str): Chemin du fichier
            - updated_at (datetime): Date de mise à jour

    Raises:
        HTTPException:
            - 400: Fichier invalide
            - 404: Utilisateur non trouvé
            - 413: Fichier trop volumineux
            - 415: Format non supporté
            - 500: Erreur de traitement
    """
    return user_service.upload_profile(db=db, user_id=user_id, file=file)

@router.get("/profile_picture/{file_name}", response_model=user_schemas.User)
def get_profile_picture(file_name: str, db: Session = Depends(get_db)):
    """
    Récupérer la photo de profil d'un utilisateur.

    Cet endpoint permet de récupérer le fichier image
    de la photo de profil d'un utilisateur.

    Args:
        file_name (str): 
            Nom du fichier avec extension
            (ex: 'profile_123.jpg')
        db (Session): 
            Session de base de données

    Returns:
        FileResponse: 
            Fichier image avec:
            - Content-Type: image/jpeg ou image/png
            - Headers de cache

    Raises:
        HTTPException:
            - 404: Fichier non trouvé
            - 410: Fichier supprimé
            - 500: Erreur de lecture
    """
    return user_service.get_profile_picture(db=db, file_name=file_name)

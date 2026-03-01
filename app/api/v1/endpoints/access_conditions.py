"""
Access Condition API Endpoints

These endpoints allow for managing access conditions in the system. The access condition can involve various factors like condition type, minimum education level, mark, mention, graduation year, age, or domains.

Routes:
    - POST /access_conditions: Create a new access condition.
    - GET /access_conditions: Retrieve all access conditions (with pagination support).
    - GET /access_conditions/{access_condition_id}: Retrieve a specific access condition by its ID.
    - PUT /access_conditions/{access_condition_id}: Update an access condition by its ID.
    - DELETE /access_conditions/{access_condition_id}: Delete an access condition by its ID.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.decorators.v1.permissions import require_permissions
from app.services.v1 import access_condition_service
from app.utils.database import get_db
from app.schemas.v1 import access_condition as access_condition_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.auth import get_current_user
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/access_conditions")


# Add access condition in database
@router.post("/", response_model=access_condition_schemas.AccessCondition)
@require_permissions([PermissionEnum.CREATE_ACCESS_CONDITION_SA])
def create_access_condition(
    access_condition: access_condition_schemas.AccessConditionInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Créer une nouvelle condition d'accès.

    Cette fonction permet d'enregistrer une condition d'accès en base de données.
    Les conditions définissent les critères d'éligibilité pour un candidat 
    (par exemple niveau d'éducation, note minimale, âge maximum, etc.).

    Args:
        access_condition (AccessConditionInput): 
            Données de la condition à créer, incluant :
              - condition_type (str) : Type de condition (ex. "EDUCATION_LEVEL", "AGE")
              - min_education_level_id (int, optionnel) : Niveau minimum requis
              - min_mark (float, optionnel) : Note minimale exigée
              - min_mention (str, optionnel) : Mention minimale
              - min_graduation_year (int, optionnel) : Année de graduation minimum
              - max_age (int, optionnel) : Âge maximum autorisé
              - domains (List[str], optionnel) : Domaines spécifiques
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur actuellement authentifié.

    Returns:
        AccessCondition: Objet créé représentant la condition d'accès.

    Raises:
        HTTPException: 
            - 400 si les données sont invalides ou incomplètes
            -s 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
    """
    return access_condition_service.create_access_condition(
        db=db, access_condition=access_condition, current_user=current_user
    )


# Get all access conditions, with optional pagination
@router.get("/", response_model=list[access_condition_schemas.AccessCondition])
@require_permissions([PermissionEnum.READ_ACCESS_CONDITIONS,PermissionEnum.READ_ACCESS_CONDITIONS_SA, PermissionEnum.READ_FILIERE_SCHOOL_SITE_SA], _or=True)
def read_access_conditions(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupérer la liste de toutes les conditions d'accès avec pagination optionnelle.
    
    Cette endpoint permet de lister toutes les conditions d'accès enregistrées dans le système,
    avec possibilité de pagination. Les conditions d'accès définissent les critères requis
    pour qu'un candidat puisse postuler (niveau d'étude, notes, mentions, etc.).
    
    Args:
        skip (int, optionnel): 
            Nombre d'enregistrements à sauter (pour la pagination). Par défaut : 0.
        limit (int, optionnel): 
            Nombre maximum d'enregistrements à retourner. Par défaut : 10.
        db (Session): 
            Session SQLAlchemy pour l'accès à la base de données.
        current_user (User): 
            Utilisateur authentifié (vérification des permissions via décorateur).
            
    Returns:
        List[AccessCondition]: 
            Liste des objets AccessCondition représentant les conditions d'accès.
            
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a aucune des permissions requises :
              * READ_ACCESS_CONDITIONS
              * READ_ACCESS_CONDITIONS_SA
              * READ_FILIERE_SCHOOL_SITE_SA
    """
    access_conditions = access_condition_service.get_access_conditions(
        db, skip=skip, limit=limit, current_user=current_user
    )
    return access_conditions


# Get access condition by ID
@router.get("/{access_condition_id}", response_model=access_condition_schemas.AccessCondition)
@require_permissions([PermissionEnum.READ_ACCESS_CONDITIONS_SA, ])
def read_access_condition(
    access_condition_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupérer une condition d'accès spécifique par son ID.
    
    Cette fonction permet d'obtenir les détails complets d'une condition d'accès
    en se basant sur son identifiant unique. L'accès est restreint aux utilisateurs
    avec la permission READ_ACCESS_CONDITIONS_SA.
    
    Args:
        access_condition_id (int): 
            L'identifiant unique de la condition d'accès à récupérer.
        db (Session): 
            Session SQLAlchemy pour l'accès à la base de données.
        current_user (User): 
            Utilisateur authentifié (vérifié via le décorateur require_permissions).
            
    Returns:
        AccessCondition: 
            L'objet AccessCondition complet correspondant à l'ID demandé,
            contenant tous les champs (type, niveau d'étude, notes, etc.).
            
    Raises:
        HTTPException:
            - 404 si aucune condition d'accès ne correspond à l'ID fourni
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas la permission requise
    """
    db_access_condition = access_condition_service.get_access_condition(
        db, access_condition_id=access_condition_id
    )
    if db_access_condition is None:
        raise HTTPException(status_code=404, detail="Access condition not found")
    return db_access_condition


# Update access condition
@router.put("/{access_condition_id}", response_model=access_condition_schemas.AccessCondition)
@require_permissions([PermissionEnum.UPDATE_ACCESS_CONDITION_SA])
def update_physique_access_condition(
    access_condition_id: int,
    access_condition: access_condition_schemas.AccessConditionInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Mettre à jour une condition d'accès existante.
    
    Cette fonction permet de modifier les attributs d'une condition d'accès existante
    en se basant sur son ID. Seuls les utilisateurs avec la permission UPDATE_ACCESS_CONDITION_SA
    peuvent effectuer cette opération.
    
    Args:
        access_condition_id (int): 
            L'identifiant unique de la condition d'accès à modifier.
        access_condition (AccessConditionInput): 
            Objet contenant les nouvelles valeurs des champs, incluant :
              - condition_type (str): Type de condition
              - min_education_level_id (int, optionnel)
              - min_mark (float, optionnel)
              - min_mention (str, optionnel)
              - min_graduation_year (int, optionnel)
              - max_age (int, optionnel)
              - domains (List[str], optionnel)
        db (Session): 
            Session SQLAlchemy pour l'accès à la base de données.
        current_user (User): 
            Utilisateur authentifié (vérification des permissions).
            
    Returns:
        AccessCondition: 
            L'objet AccessCondition mis à jour avec les nouvelles valeurs.
            
    Raises:
        HTTPException:
            - 404 si la condition d'accès n'existe pas
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas la permission requise
    """
    return access_condition_service.update_access_condition(
        db=db,
        access_condition_id=access_condition_id,
        access_condition=access_condition,
        current_user=current_user,
    )


# Delete access condition
@router.delete("/{access_condition_id}")
@require_permissions([PermissionEnum.DELETE_ACCESS_CONDITION_SA])
def delete_access_condition(
    access_condition_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Supprimer définitivement une condition d'accès par son ID.

    Cette fonction permet de supprimer une condition d'accès existante de la base de données.
    Seuls les utilisateurs avec les permissions DELETE_ACCESS_CONDITION_SA peuvent effectuer cette action.

    Args:
        access_condition_id (int): 
            L'identifiant unique de la condition d'accès à supprimer.
        db (Session): 
            Session de base de données SQLAlchemy.
        current_user (User): 
            Utilisateur actuellement authentifié (vérifié via le décorateur require_permissions).

    Returns:
        dict: 
            Message de confirmation de la suppression avec le format :
            {"message": "Access condition deleted successfully"}

    Raises:
        HTTPException:
            - 404 si la condition d'accès n'existe pas
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
    """
    return access_condition_service.delete_access_condition(
        db=db, access_condition_id=access_condition_id
    )

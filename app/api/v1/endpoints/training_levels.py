from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.decorators.v1.permissions import require_permissions
from app.services.v1 import training_level_service
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.schemas.v1 import training_level as training_level_schemas
from app.utils.enums.permissions_enum import PermissionEnum
from app.schemas.v1 import user as user_schemas
from typing import Optional

router = APIRouter(prefix="/training_levels")

#admin
@router.post("/", response_model=training_level_schemas.TrainingLevel)
@require_permissions([PermissionEnum.CREATE_TRAINING_LEVEL])
def create_training_level(
    training_level: training_level_schemas.TrainingLevelInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Créer un nouveau niveau de formation.

    Cette fonction permet d'ajouter un niveau de formation dans le système.
    Les niveaux définissent les étapes du parcours académique.
    Nécessite CREATE_TRAINING_LEVEL.

    Args:
        training_level (TrainingLevelInput): 
            Objet contenant:
            - name (str): Nom unique du niveau
            - order (int): Ordre dans la hiérarchie
            - min_education_level_id (int): ID du niveau éducatif minimum requis
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        TrainingLevel: 
            Niveau créé contenant:
            - id (int): ID unique
            - name (str): Nom du niveau
            - order (int): Position hiérarchique
            - created_at (datetime): Date de création

    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 409: Nom déjà utilisé
            - 422: Erreur de validation
    """
    return training_level_service.create_training_level(
        db=db, training_level=training_level
    )


#admin
@router.get("/{training_level_id}", response_model=training_level_schemas.TrainingLevel)
@require_permissions([PermissionEnum.READ_TRAINING_LEVEL])
def read_training_level(training_level_id: int, db: Session = Depends(get_db), current_user: user_schemas.User = Depends(get_current_user)):
    """
    Récupérer un niveau de formation spécifique.

    Cette fonction permet d'obtenir les détails complets d'un niveau
    de formation en utilisant son identifiant unique.
    Nécessite READ_TRAINING_LEVEL.

    Args:
        training_level_id (int): 
            ID du niveau (>0)
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        TrainingLevel: 
            Objet contenant:
            - id (int): ID unique
            - name (str): Nom du niveau
            - order (int): Position hiérarchique
            - min_education_level_id (int): ID niveau éducatif minimum
            - created_at (datetime): Date de création

    Raises:
        HTTPException:
            - 403: Permissions insuffisantes
            - 404: Niveau non trouvé
            - 500: Erreur serveur interne
    """
    db_training_level = training_level_service.get_training_level(
        db, training_level_id=training_level_id
    )
    return db_training_level


#open
@router.get("/", response_model=list[training_level_schemas.TrainingLevel])
def read_training_levels(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
):
    """
    Lister tous les niveaux de formation.

    Cet endpoint retourne tous les niveaux disponibles
    avec possibilité de pagination. Accessible sans authentification.

    Args:
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): 
            Nombre maximum d'enregistrements à retourner
        db (Session): 
            Session de base de données

    Returns:
        List[TrainingLevel]: 
            Liste des niveaux contenant pour chacun:
            - id (int): ID unique
            - name (str): Nom du niveau
            - order (int): Position hiérarchique
            - min_education_level_id (int): ID niveau éducatif minimum

    Raises:
        HTTPException:
            - 500: Erreur serveur interne
    """
    training_levels = training_level_service.get_training_levels(
        db, skip=skip, limit=limit
    )
    return training_levels


#admin
@router.put("/{training_level_id}", response_model=training_level_schemas.TrainingLevel)
@require_permissions([PermissionEnum.UPDATE_TRAINING_LEVEL])
def update_training_level(
    training_level_id: int,
    training_level: training_level_schemas.TrainingLevelInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Mettre à jour un niveau de formation existant.

    Cet endpoint permet de modifier un niveau existant
    tout en conservant son historique. Nécessite UPDATE_TRAINING_LEVEL.

    Args:
        training_level_id (int): 
            ID du niveau à modifier (>0)
        training_level (TrainingLevelInput): 
            Nouvelles données contenant:
            - name (str): Nouveau nom
            - order (int): Nouvelle position hiérarchique
            - min_education_level_id (int): Nouveau niveau éducatif minimum requis
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        TrainingLevel: 
            Niveau mis à jour avec:
            - Toutes les nouvelles valeurs
            - updated_at (datetime): Date de modification
            - updated_by (int): ID du modificateur

    Raises:
        HTTPException:
            - 400: Données invalides
            - 403: Permissions insuffisantes
            - 404: Niveau non trouvé
            - 409: Nom déjà utilisé
            - 422: Erreur de validation
    """
    return training_level_service.update_training_level(
        db=db, training_level_id=training_level_id, training_level=training_level
    )


#admin
@router.delete("/{training_level_id}")
@require_permissions([PermissionEnum.DELETE_TRAINING_LEVEL])
def delete_training_level(training_level_id: int, db: Session = Depends(get_db), current_user: user_schemas.User = Depends(get_current_user)):
    """
    Supprimer définitivement un niveau de formation.

    Cet endpoint permet de supprimer un niveau existant
    et toutes ses dépendances associées. Nécessite DELETE_TRAINING_LEVEL.

    Args:
        training_level_id (int): 
            ID du niveau à supprimer (>0)
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        dict: 
            Message de confirmation contenant:
            - message (str): "Niveau supprimé avec succès"
            - training_level_id (int): ID du niveau supprimé
            - deleted_at (datetime): Date de suppression
            - deleted_by (int): ID de l'utilisateur

    Raises:
        HTTPException:
            - 403: Permissions insuffisantes
            - 404: Niveau non trouvé
            - 500: Erreur serveur interne
    """
    return training_level_service.delete_training_level(
        db=db, training_level_id=training_level_id
    )

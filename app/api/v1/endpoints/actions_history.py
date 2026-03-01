from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    BackgroundTasks,
    File,
    UploadFile,
    Form,
    Query,
)
from sqlalchemy.orm import Session
from app.services.v1 import action_history_service
from app.utils.database import get_db
from app.schemas.v1 import action_history as action_history_schemas
from typing import Optional

router = APIRouter(prefix="/actions_history")


# Get all actions history, with optional pagination
@router.get("/", response_model=list[action_history_schemas.ActionHistory])
def read_actions_history(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
):
    """
    Récupère l'historique des actions avec pagination optionnelle.
    
    Cette fonction permet de lister toutes les actions enregistrées dans le système,
    avec possibilité de pagination pour gérer les volumes importants de données.
    
    Args:
        skip (Optional[int]): Nombre d'enregistrements à sauter (défaut: 0).
        limit (Optional[int]): Nombre maximum d'enregistrements à retourner (défaut: 10).
        db (Session): Session de base de données SQLAlchemy.
    
    Returns:
        list[ActionHistory]: Liste des objets ActionHistory correspondant aux critères.
    
    Raises:
        HTTPException:
            - 500 en cas d'erreur interne du serveur
    """
    actions_history = action_history_service.get_actions_history(
        db, skip=skip, limit=limit
    )
    return actions_history


@router.get("/search", response_model=list[action_history_schemas.ActionHistory])
def search_actions_history(
    search_action_history: action_history_schemas.SearchActionsHistoryInput,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
):
    """
    Recherche dans l'historique des actions selon des critères spécifiques.
    
    Cette fonction permet de filtrer les actions enregistrées en fonction de critères
    définis dans le schéma SearchActionsHistoryInput (comme student_id, user_id, etc.).
    
    Args:
        search_action_history (SearchActionsHistoryInput): Schéma contenant les critères de recherche.
        skip (Optional[int]): Nombre d'enregistrements à sauter (défaut: 0).
        limit (Optional[int]): Nombre maximum d'enregistrements à retourner (défaut: 10).
        db (Session): Session de base de données SQLAlchemy.
    
    Returns:
        list[ActionHistory]: Liste des objets ActionHistory correspondant aux critères.
    
    Raises:
        HTTPException:
            - 400 si les critères de recherche sont invalides
            - 500 en cas d'erreur interne du serveur
    """
    actions_history = action_history_service.search_actions_history(
        db=db, search_action_history=search_action_history, skip=skip, limit=limit
    )
    return actions_history


# Get action history by ID
@router.get("/{action_history_id}", response_model=action_history_schemas.ActionHistory)
def read_action_history(action_history_id: int, db: Session = Depends(get_db)):
    """
    Récupère un historique d'action spécifique par son identifiant.
    
    Cette fonction permet d'obtenir les détails complets d'une action spécifique
    à partir de son identifiant unique dans le système.
    
    Args:
        action_history_id (int): Identifiant unique de l'action à récupérer.
        db (Session): Session de base de données SQLAlchemy.
    
    Returns:
        ActionHistory: Objet ActionHistory correspondant à l'identifiant demandé.
    
    Raises:
        HTTPException:
            - 404 si l'action n'est pas trouvée
            - 500 en cas d'erreur interne du serveur
    """
    db_action_history = action_history_service.get_action_history(
        db, action_history_id=action_history_id
    )
    if db_action_history is None:
        raise HTTPException(status_code=404, detail="Access condition not found")
    return db_action_history

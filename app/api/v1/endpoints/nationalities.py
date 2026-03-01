from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.decorators.v1.disable_route import disable_route
from app.decorators.v1.permissions import require_permissions
from app.services.v1 import nationality_service
from app.utils.database import get_db
from app.schemas.v1 import nationality as nationality_schemas
from typing import Optional

# Creating an APIRouter instance with a prefix for all routes
router = APIRouter(prefix="/nationalities")


@router.post("/", response_model=nationality_schemas.Nationality)
@disable_route()
def create_nationality(
    nationality: nationality_schemas.NationalityInput, db: Session = Depends(get_db)
):
    """
    Crée une nouvelle nationalité dans le système.
    
    Cette fonction permet d'enregistrer une nouvelle nationalité
    qui pourra être associée à des étudiants ou d'autres entités.
    
    Args:
        nationality (NationalityInput): Données de la nationalité à créer contenant :
            - name: Nom complet de la nationalité
            - country_id: Identifiant du pays associé (optionnel)
        db (Session): Session de base de données SQLAlchemy.
    
    Returns:
        Nationality: Objet représentant la nationalité créée avec son ID.
    
    Raises:
        HTTPException:
            - 400 si les données sont invalides ou incomplètes
            - 409 si la nationalité existe déjà
    """
    return nationality_service.create_nationality(db=db, nationality=nationality)


@router.get("/{nationality_id}", response_model=nationality_schemas.Nationality)
def read_nationality(nationality_id: int, db: Session = Depends(get_db)):
    """
    Récupère une nationalité spécifique par son identifiant unique.
    
    Cette endpoint permet d'obtenir les informations complètes d'une nationalité
    enregistrée dans le système en utilisant son ID unique.
    
    Args:
        nationality_id (int): Identifiant unique de la nationalité à récupérer.
        db (Session): Session de base de données SQLAlchemy.
    
    Returns:
        Nationality: Objet contenant tous les détails de la nationalité demandée,
            incluant son nom et l'ID du pays associé le cas échéant.
    
    Raises:
        HTTPException:
            - 404 si aucune nationalité ne correspond à l'ID fourni
            - 400 en cas d'erreur lors de la récupération
    """
    db_nationality = nationality_service.get_nationality(
        db, nationality_id=nationality_id
    )
    return db_nationality


@router.get("/", response_model=list[nationality_schemas.Nationality])
def read_nationalities(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
):
    """
    Récupère toutes les nationalités avec pagination optionnelle.
    
    Cette fonction retourne la liste complète des nationalités enregistrées
    avec possibilité de pagination via les paramètres skip et limit.
    
    Args:
        skip (int, optional): Nombre d'enregistrements à sauter (pour la pagination).
        limit (int, optional): Nombre maximum d'enregistrements à retourner.
        db (Session): Session de base de données SQLAlchemy.
    
    Returns:
        List[Nationality]: Liste des nationalités avec leurs détails complets.
    
    Raises:
        HTTPException:
            - 400 en cas d'erreur lors de la récupération
    """
    nationalities = nationality_service.get_nationalities(db, skip=skip, limit=limit)
    return nationalities


@router.put("/{nationality_id}", response_model=nationality_schemas.Nationality)
@disable_route()
def update_nationality(
    nationality_id: int,
    nationality: nationality_schemas.NationalityInput,
    db: Session = Depends(get_db),
):
    """
    Met à jour une nationalité existante.
    
    Cette fonction permet de modifier les informations d'une nationalité existante
    (nom, pays associé) en utilisant son identifiant unique.
    
    Args:
        nationality_id (int): Identifiant unique de la nationalité à modifier.
        nationality (NationalityInput): Nouvelles données de la nationalité contenant :
            - name: Nouveau nom complet
            - country_id: Nouvel identifiant de pays associé (optionnel)
        db (Session): Session de base de données SQLAlchemy.
    
    Returns:
        Nationality: Nationalité mise à jour avec les nouvelles informations.
    
    Raises:
        HTTPException:
            - 404 si la nationalité n'est pas trouvée
            - 400 si les données sont invalides
            - 409 si le nouveau nom existe déjà
    """
    return nationality_service.update_nationality(
        db=db, nationality_id=nationality_id, nationality=nationality
    )


@router.delete("/{nationality_id}")
@disable_route()
def delete_nationality(nationality_id: int, db: Session = Depends(get_db)):
    """
    Supprime une nationalité existante.
    
    Cette fonction permet de supprimer définitivement une nationalité
    du système en utilisant son identifiant unique.
    
    Args:
        nationality_id (int): Identifiant unique de la nationalité à supprimer.
        db (Session): Session de base de données SQLAlchemy.
    
    Returns:
        dict: Message de confirmation de la suppression.
            - message: "Nationality deleted successfully"
    
    Raises:
        HTTPException:
            - 404 si la nationalité n'est pas trouvée
            - 400 si la nationalité est utilisée et ne peut être supprimée
    """
    return nationality_service.delete_nationality(db=db, nationality_id=nationality_id)

from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.v1.favorite_filter import FavoriteFilter as FavoriteFilterModel
from app.models.v1.student import Student as StudentModel
from app.schemas.v1.favorite_filter import FavoriteFilterCreate, FavoriteFilterUpdate
from app.utils.helpers import user_has_role
import json

def create_favorite_filter(db: Session, student_id: int, filter_data: FavoriteFilterCreate):
    """
    Crée un nouveau filtre favori pour un étudiant.

    Args:
        db (Session): Session de la base de données.
        student_id (int): ID de l'étudiant.
        filter_data (FavoriteFilterCreate): Données du filtre favori.

    Returns:
        FavoriteFilterModel: Le filtre favori créé.
    """
    # Vérifier si l'étudiant existe
    student = db.query(StudentModel).filter(StudentModel.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    # Vérifier si un filtre avec le même nom existe déjà
    existing_filter = (
        db.query(FavoriteFilterModel)
        .filter(FavoriteFilterModel.name == filter_data.name, FavoriteFilterModel.student_id == student_id)
        .first()
    )
    if existing_filter:
        raise HTTPException(status_code=400, detail="A filter with this name already exists.")

    # Préparer les données du filtre (s'assurer qu'elles sont au format JSON)
    filter_data_json = filter_data.filter_data
    if not isinstance(filter_data_json, dict) and isinstance(filter_data_json, str):
        try:
            filter_data_json = json.loads(filter_data_json)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid JSON format for filter_data")

    # Créer le filtre favori
    # Note: nous ne spécifions pas created_at et updated_at
    # pour laisser le modèle utiliser ses valeurs par défaut
    new_filter = FavoriteFilterModel(
        name=filter_data.name,
        filter_data=filter_data_json,
        student_id=student_id,
    )
    db.add(new_filter)
    db.commit()
    db.refresh(new_filter)
    return new_filter

def get_favorite_filters(db: Session, student_id: int):
    """
    Récupère tous les filtres favoris d'un étudiant.

    Args:
        db (Session): Session de la base de données.
        student_id (int): ID de l'étudiant.

    Returns:
        List[FavoriteFilterModel]: Liste des filtres favoris.
    """
    return db.query(FavoriteFilterModel).filter(FavoriteFilterModel.student_id == student_id).all()

def update_favorite_filter(db: Session, student_id: int, filter_id: int, update_data: FavoriteFilterUpdate):
    """
    Met à jour un filtre favori.

    Args:
        db (Session): Session de la base de données.
        student_id (int): ID de l'étudiant.
        filter_id (int): ID du filtre favori.
        update_data (FavoriteFilterUpdate): Données mises à jour.

    Returns:
        FavoriteFilterModel: Le filtre favori mis à jour.
    """
    filter_to_update = db.query(FavoriteFilterModel).filter(FavoriteFilterModel.id == filter_id, FavoriteFilterModel.student_id == student_id).first()

    if not filter_to_update:
        raise HTTPException(status_code=404, detail="Favorite filter not found")

    # Mettre à jour le nom si fourni
    if update_data.name is not None:
        filter_to_update.name = update_data.name

    # Mettre à jour les données du filtre si fournies
    if update_data.filter_data is not None:
        filter_data_json = update_data.filter_data
        if not isinstance(filter_data_json, dict) and isinstance(filter_data_json, str):
            try:
                filter_data_json = json.loads(filter_data_json)
            except json.JSONDecodeError:
                raise HTTPException(status_code=400, detail="Invalid JSON format for filter_data")
        filter_to_update.filter_data = filter_data_json

    db.commit()
    db.refresh(filter_to_update)
    return filter_to_update

def delete_favorite_filter(db: Session, student_id: int, filter_id: int):
    """
    Supprime un filtre favori.

    Args:
        db (Session): Session de la base de données.
        student_id (int): ID de l'étudiant.
        filter_id (int): ID du filtre favori.

    Returns:
        dict: Message de confirmation.
    """
    filter_to_delete = db.query(FavoriteFilterModel).filter(FavoriteFilterModel.id == filter_id, FavoriteFilterModel.student_id == student_id).first()

    if not filter_to_delete:
        raise HTTPException(status_code=404, detail="Favorite filter not found")

    db.delete(filter_to_delete)
    db.commit()
    return {"message": "Favorite filter deleted successfully"}

def delete_favorite_filter_by_name(db: Session, student_id: int, filter_name: str):
    """
    Supprime un filtre favori en utilisant son nom.

    Args:
        db (Session): Session de la base de données.
        student_id (int): ID de l'étudiant.
        filter_name (str): Nom du filtre favori.

    Returns:
        dict: Message de confirmation.
    """
    filter_to_delete = db.query(FavoriteFilterModel).filter(
        FavoriteFilterModel.name == filter_name,
        FavoriteFilterModel.student_id == student_id
    ).first()

    if not filter_to_delete:
        raise HTTPException(status_code=404, detail="Favorite filter not found")

    db.delete(filter_to_delete)
    db.commit()
    return {"message": f"Favorite filter deleted successfully"}
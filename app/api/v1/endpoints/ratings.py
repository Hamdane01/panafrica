from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.decorators.v1.permissions import require_permissions
from app.services.v1 import rating_service
from app.utils.auth import get_current_student, get_current_user
from app.utils.database import get_db
from app.schemas.v1 import rating as rating_schemas
from app.schemas.v1 import student as student_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/ratings")


# student
@router.post("/rate_school_site", response_model=rating_schemas.Rating)
def rate_school_site(
    rating: rating_schemas.RatingInput,
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student),
):
    """
    Permet à un étudiant d'évaluer un établissement scolaire.

    Cet endpoint enregistre une évaluation complète d'un établissement par un étudiant,
    incluant une note numérique et un commentaire optionnel.

    Args:
        rating (RatingInput): Contient :
            - school_site_id: ID de l'établissement évalué
            - value: Note entre 1 et 5
            - comment: Commentaire optionnel
            - anonymous: Booléen pour évaluation anonyme
        db (Session): Session SQLAlchemy pour accès DB.
        current_student (Student): Étudiant authentifié effectuant l'évaluation.

    Returns:
        Rating: Objet Rating créé avec tous les détails.

    Raises:
        HTTPException:
            - 400 si la note est invalide
            - 401 si non authentifié
            - 404 si l'établissement n'existe pas
    """
    return rating_service.rate_school_site(db=db, rating=rating, current_student=current_student)


# student
@router.post("/rate_app", response_model=rating_schemas.Rating)
def rate_app(
    rating: rating_schemas.RatingInput,
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student),
):
    """
    Permet à un étudiant d'évaluer l'application.

    Enregistre une évaluation de l'application mobile par un étudiant,
    indépendamment des évaluations d'établissements.

    Args:
        rating (RatingInput): Contient :
            - value: Note entre 1 et 5
            - comment: Commentaire optionnel
            - anonymous: Booléen pour évaluation anonyme
        db (Session): Session SQLAlchemy pour accès DB.
        current_student (Student): Étudiant authentifié effectuant l'évaluation.

    Returns:
        Rating: Objet Rating créé avec tous les détails.

    Raises:
        HTTPException:
            - 400 si la note est invalide
            - 401 si non authentifié
    """
    return rating_service.rate_app(db=db, rating=rating, current_student=current_student)


# open
@router.get("/average_rating/{school_site_id}", response_model=float)
def get_average_rating(
    school_site_id: int, db: Session = Depends(get_db)
):
    """
    Récupère la note moyenne d'un établissement scolaire.

    Calcule et retourne la moyenne des notes (1-5) pour un établissement donné.
    Endpoint public accessible sans authentification.

    Args:
        school_site_id (int): ID de l'établissement scolaire.
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        float: Note moyenne arrondie à 1 décimale (entre 1.0 et 5.0).

    Raises:
        HTTPException:
            - 404 si l'établissement n'existe pas ou n'a pas de notes
    """
    return rating_service.get_average_rating(db=db, school_site_id=school_site_id)


# ⚠️ IMPORTANT: Cette route doit être AVANT /{student_id}/{school_site_id}
# open
@router.get("/school_site_data/{school_site_id}", response_model=rating_schemas.SchoolSiteRatingData)
def get_school_site_rating_data(
    school_site_id: int, 
    db: Session = Depends(get_db)
):
    """
    Récupère les données complètes d'évaluation d'un établissement.

    Retourne une analyse détaillée des évaluations incluant :
    - Distribution des notes (nombre de 1 étoiles, 2 étoiles, etc.)
    - Derniers commentaires
    - Statistiques globales
    Endpoint public accessible sans authentification.

    Args:
        school_site_id (int): ID de l'établissement scolaire.
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        SchoolSiteRatingData: Contient :
            - average_rating: Note moyenne
            - rating_count: Nombre total d'évaluations
            - distribution: Dictionnaire {1: count, 2: count, ...}
            - recent_reviews: Liste des derniers commentaires

    Raises:
        HTTPException:
            - 404 si l'établissement n'existe pas
    """
    return rating_service.get_school_site_rating_data(db=db, school_site_id=school_site_id)


# open
@router.get("/", response_model=List[rating_schemas.Rating])
def get_app_ratings(
    db: Session = Depends(get_db)
):
    """
    Récupère les évaluations générales de l'application.

    Liste toutes les évaluations concernant l'application mobile elle-même
    (non liées à des établissements spécifiques).
    Endpoint public accessible sans authentification.

    Args:
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        List[Rating]: Liste des évaluations avec :
            - value: Note donnée
            - comment: Commentaire associé
            - created_at: Date de création
            - anonymous: Si l'évaluation est anonyme

    Raises:
        HTTPException:
            - 500 en cas d'erreur serveur
    """
    db_rating = rating_service.get_ratings(db)
    return db_rating


# admin & school
@router.get("/all", response_model=List[rating_schemas.Rating])
@require_permissions([PermissionEnum.READ_RATING_SA, PermissionEnum.READ_RATING], _or=True, return_list=True)
def get_all_ratings(
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
    possessed_required: List[PermissionEnum] = []
):
    """
    Récupère toutes les évaluations (admin/école).

    Cet endpoint retourne l'ensemble des évaluations (établissements et app).
    Nécessite READ_RATING_SA (admin) ou READ_RATING (école).

    Args:
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
        possessed_required (List[PermissionEnum]): Permissions possédées.

    Returns:
        List[Rating]: Liste complète de toutes les évaluations avec détails complets.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    return rating_service.get_all_ratings(db)


# student
@router.get("/student", response_model=List[rating_schemas.Rating])
def get_student_ratings(
    search: str,
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student)
):
    """
    Récupère les évaluations spécifiques à l'étudiant authentifié.

    Cet endpoint permet à un étudiant de consulter l'historique de ses propres évaluations
    (établissements et application), avec possibilité de filtrage par recherche textuelle.

    Args:
        search (str): Terme de recherche pour filtrer les commentaires.
        db (Session): Session SQLAlchemy pour accès DB.
        current_student (Student): Étudiant authentifié dont on veut les évaluations.

    Returns:
        List[Rating]: Liste des évaluations de l'étudiant contenant :
            - school_site_id: ID de l'établissement évalué (si applicable)
            - value: Note attribuée
            - comment: Commentaire associé
            - created_at: Date de création

    Raises:
        HTTPException:
            - 401 si non authentifié
    """
    db_rating = rating_service.get_student_ratings(db, search=search, current_student=current_student)
    return db_rating


# school
@router.get("/{student_id}/{school_site_id}", response_model=rating_schemas.Rating)
@require_permissions([PermissionEnum.READ_RATING_SA])
def get_rating_by_student_and_school_site(
    student_id: int,
    school_site_id: int,
    db: Session = Depends(get_db)
):
    """
    Récupère une évaluation spécifique étudiant/établissement.

    Cet endpoint permet aux administrateurs de consulter une évaluation précise
    d'un étudiant pour un établissement donné. Nécessite READ_RATING_SA.

    Args:
        student_id (int): ID de l'étudiant évaluateur.
        school_site_id (int): ID de l'établissement évalué.
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        Rating: Objet Rating complet contenant :
            - value: Note attribuée
            - comment: Commentaire
            - anonymous: Si l'évaluation est anonyme
            - created_at: Date de création

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si l'évaluation n'existe pas
    """
    db_rating = rating_service.get_rating_by_student_and_school_site(
        db, student_id=student_id, school_site_id=school_site_id
    )
    if not db_rating:
        raise HTTPException(status_code=404, detail="Rating not found")
    return db_rating


# admin
@router.get("/{rating_id}", response_model=rating_schemas.Rating)
@require_permissions([PermissionEnum.READ_RATING])
def read_rating(
    rating_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère une évaluation spécifique par son ID.

    Cet endpoint permet aux administrateurs de consulter n'importe quelle évaluation
    en utilisant son identifiant unique. Nécessite la permission READ_RATING.

    Args:
        rating_id (int): ID unique de l'évaluation.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié effectuant la requête.

    Returns:
        Rating: Objet Rating complet contenant tous les détails :
            - value: Note
            - comment: Commentaire
            - student_id: ID de l'étudiant
            - school_site_id: ID de l'établissement (si applicable)
            - created_at/updated_at: Dates

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si l'évaluation n'existe pas
    """
    db_rating = rating_service.get_rating(db, rating_id=rating_id)
    if not db_rating:
        raise HTTPException(status_code=404, detail="Rating not found")
    return db_rating


@router.put("/{rating_id}", response_model=rating_schemas.Rating)
def update_rating(
    rating_id: int,
    rating: rating_schemas.RatingInput,
    db: Session = Depends(get_db)
):
    """
    Met à jour une évaluation existante.

    Permet de modifier le contenu d'une évaluation (note et/ou commentaire).
    L'historique des modifications est conservé.

    Args:
        rating_id (int): ID de l'évaluation à modifier.
        rating (RatingInput): Nouveaux contenus :
            - value: Nouvelle note (1-5)
            - comment: Nouveau commentaire
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        Rating: Objet Rating mis à jour avec les nouveaux contenus.

    Raises:
        HTTPException:
            - 400 si la note est invalide
            - 404 si l'évaluation n'existe pas
    """
    return rating_service.update_rating(db=db, rating_id=rating_id, rating=rating)


@router.put("/{rating_id}/activate", response_model=rating_schemas.Rating)
@require_permissions([PermissionEnum.ACTIVATE_RATING])
def activate_rating(
    rating_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Active une évaluation désactivée.

    Permet de réactiver une évaluation qui avait été désactivée.
    Nécessite la permission ACTIVATE_RATING.

    Args:
        rating_id (int): ID de l'évaluation à activer.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié effectuant l'opération.

    Returns:
        Rating: Objet Rating réactivé avec statut mis à jour.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si l'évaluation n'existe pas
            - 409 si l'évaluation est déjà active
    """
    return rating_service.activate_rating(db=db, rating_id=rating_id)


@router.delete("/{rating_id}")
def delete_rating(
    rating_id: int,
    db: Session = Depends(get_db)
):
    """
    Supprime définitivement une évaluation.

    Cette opération irréversible efface complètement une évaluation du système.
    Principalement utilisée pour le nettoyage ou la conformité RGPD.

    Args:
        rating_id (int): ID de l'évaluation à supprimer.
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        dict: Message de confirmation au format {'message': 'Rating deleted'}.

    Raises:
        HTTPException:
            - 404 si l'évaluation n'existe pas
            - 500 en cas d'erreur serveur
    """
    return rating_service.delete_rating(db=db, rating_id=rating_id)
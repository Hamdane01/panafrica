# app/routers/v1/review.py - Version corrigée avec permissions
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session
from math import ceil
from app.schemas.v1 import user as user_schemas

from app.utils.database import get_db
from app.services.v1.review_service import ReviewService
from app.schemas.v1.review import (
    ReviewCreate, ReviewUpdate, ReviewResponse, ReviewPublicResponse,
    ReviewModerationAction, ReviewSearch, ReviewSummary, ReviewStatistics,
    ReviewBulkAction, ReviewPaginatedResponse, ReviewStatusEnum,
    ReviewStatisticsResponse  # ← Nouveau schéma principal
)
from app.models.v1.review import Review, ReviewStatus
from app.utils.auth import get_current_user
from app.models.v1.user import User
from app.decorators.v1.permissions import require_permissions
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/reviews", tags=["Reviews"])


# ===================== ENDPOINTS PUBLICS (SANS PERMISSIONS) =====================

@router.post("/", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
def create_review(
    review_data: ReviewCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Permet à un utilisateur de soumettre un nouvel avis public.

    Cet endpoint enregistre un avis dans le système avec automatiquement :
    - L'adresse IP de l'utilisateur
    - Le user agent du navigateur
    L'accès est public pour permettre aux visiteurs du site de partager leur expérience.

    Args:
        review_data (ReviewCreate): Contient :
            - rating: Note entre 1 et 5
            - comment: Commentaire public
            - author_name: Nom affiché (optionnel)
            - author_email: Email (optionnel, pour contact)
        request (Request): Objet Request FastAPI pour métadonnées.
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        ReviewResponse: Avis créé avec :
            - id: Identifiant unique
            - rating: Note
            - comment: Commentaire
            - created_at: Date de création
            - status: Statut (pending/published)

    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 500 en cas d'erreur serveur
    """
    # Ajouter l'IP et le user agent automatiquement
    review_data.ip_address = request.client.host
    review_data.user_agent = request.headers.get("user-agent", "")
    
    try:
        review = ReviewService.create_review(db, review_data)
        return review
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erreur lors de la création de l'avis: {str(e)}"
        )


@router.get("/public", response_model=List[ReviewPublicResponse])
def get_public_reviews(
    skip: int = Query(0, ge=0, description="Nombre d'éléments à ignorer"),
    limit: int = Query(10, ge=1, le=50, description="Nombre maximum d'éléments à retourner"),
    featured_only: bool = Query(False, description="Afficher seulement les avis mis en avant"),
    db: Session = Depends(get_db)
):
    """
    Récupère les avis publiés pour affichage sur le site vitrine.

    Cet endpoint retourne une liste paginée d'avis validés et publiés,
    avec possibilité de filtrer sur les avis mis en avant.
    Accessible sans authentification.

    Args:
        skip (int): Offset pour la pagination (défaut: 0).
        limit (int): Nombre max d'avis à retourner (1-50, défaut: 10).
        featured_only (bool): Si True, ne retourne que les avis featured.
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        List[ReviewPublicResponse]: Liste des avis contenant :
            - rating: Note
            - comment: Commentaire
            - author_name: Nom affiché
            - created_at: Date
            - is_featured: Si l'avis est mis en avant

    Raises:
        HTTPException:
            - 400 si les paramètres sont invalides
    """
    reviews = ReviewService.get_published_reviews(
        db=db, 
        skip=skip, 
        limit=limit, 
        featured_only=featured_only
    )
    return reviews


@router.get("/public/summary", response_model=ReviewSummary)
def get_public_review_summary(db: Session = Depends(get_db)):
    """
    Récupère les statistiques agrégées des avis publiés.

    Calcule et retourne les métriques globales des avis :
    - Note moyenne
    - Distribution des notes (1-5 étoiles)
    - Nombre total d'avis
    Accessible sans authentification.

    Args:
        db (Session): Session SQLAlchemy pour accès DB.

    Returns:
        ReviewSummary: Contient :
            - average_rating: Note moyenne (1-5)
            - total_reviews: Nombre total d'avis
            - rating_distribution: Dictionnaire {1: count, 2: count, ...}
            - featured_count: Nombre d'avis mis en avant

    Raises:
        HTTPException:
            - 500 en cas d'erreur de calcul
    """
    return ReviewService.get_review_summary(db)


# ===================== ENDPOINTS ADMIN (AVEC PERMISSIONS) =====================

# Si vous utilisez le schéma simplifié, voici l'endpoint :

@router.get("/admin", response_model=ReviewPaginatedResponse)
@require_permissions([PermissionEnum.READ_REVIEW])
def get_reviews_admin(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[ReviewStatusEnum] = Query(None, description="Filtrer par statut"),
    rating: Optional[int] = Query(None, ge=1, le=5, description="Filtrer par note"),
    is_featured: Optional[bool] = Query(None, description="Filtrer par avis mis en avant"),
    is_verified: Optional[bool] = Query(None, description="Filtrer par avis vérifiés"),
    program: Optional[str] = Query(None, description="Filtrer par programme"),
    name: Optional[str] = Query(None, description="Rechercher par nom"),
    order_by: str = Query("created_at", description="Champ de tri"),
    order_direction: str = Query("desc", pattern="^(asc|desc)$", description="Direction du tri"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les avis avec filtres avancés pour l'administration.

    Cet endpoint fournit une interface complète de gestion des avis pour les administrateurs,
    avec pagination, filtres multiples et tri personnalisable.
    Nécessite la permission READ_REVIEW.

    Args:
        skip (int): Offset pour pagination (défaut: 0).
        limit (int): Nombre max d'avis par page (1-100, défaut: 20).
        status (Optional[ReviewStatusEnum]): Statut des avis (pending/published/archived).
        rating (Optional[int]): Note spécifique (1-5).
        is_featured (Optional[bool]): Si True, seulement les avis mis en avant.
        is_verified (Optional[bool]): Si True, seulement les avis vérifiés.
        program (Optional[str]): Filtre par programme/formation.
        name (Optional[str]): Recherche textuelle sur le nom.
        order_by (str): Champ de tri (created_at/rating/published_at).
        order_direction (str): Direction du tri (asc/desc, défaut: desc).
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié effectuant la requête.

    Returns:
        ReviewPaginatedResponse: Réponse paginée contenant :
            - items: Liste des avis avec détails complets
            - total: Nombre total d'avis correspondants
            - page: Page actuelle
            - size: Taille de la page
            - pages: Nombre total de pages

    Raises:
        HTTPException:
            - 400 si les paramètres sont invalides
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 500 en cas d'erreur serveur
    """
    try:
        search_params = ReviewSearch(
            status=status,
            rating=rating,
            is_featured=is_featured,
            is_verified=is_verified,
            program=program,
            name=name
        )
        
        reviews, total = ReviewService.get_reviews(
            db=db,
            search_params=search_params,
            skip=skip,
            limit=limit,
            order_by=order_by,
            order_direction=order_direction
        )
        
        pages = ceil(total / limit) if total > 0 else 0
        
        # Conversion avec relations simplifiées
        review_responses = []
        for review in reviews:
            # Récupérer les noms des utilisateurs si nécessaire
            reviewed_by_name = None
            if review.reviewed_by:
                reviewed_by_name = getattr(review.reviewed_by, 'name', None)
            
            updated_by_name = None
            if review.updated_by:
                updated_by_name = getattr(review.updated_by, 'name', None)
            
            review_response = ReviewResponse(
                # Champs de base
                id=review.id,
                name=review.name,
                email=review.email,
                rating=review.rating,
                comment=review.comment,
                program=review.program,
                
                # Champs de statut
                status=review.status,
                rejection_reason=review.rejection_reason,
                is_verified=review.is_verified,
                is_featured=review.is_featured,
                is_active=review.is_active,
                ip_address=review.ip_address,
                
                # Métadonnées de modération avec noms seulement
                reviewed_by_id=review.reviewed_by_id,
                reviewed_by_name=reviewed_by_name,
                reviewed_at=review.reviewed_at,
                updated_by_id=review.updated_by_id,
                updated_by_name=updated_by_name,
                published_at=review.published_at,
                archived_at=review.archived_at,
                
                # Timestamps
                created_at=review.created_at,
                updated_at=review.updated_at,
                
                # Propriétés calculées
                is_displayable=review.is_displayable,
                awaiting_moderation=review.awaiting_moderation,
                is_moderated=review.is_moderated,
                stars_display=review.stars_display,
                display_name=review.display_name
            )
            review_responses.append(review_response)
        
        return ReviewPaginatedResponse(
            items=review_responses,
            total=total,
            page=(skip // limit) + 1,
            size=limit,
            pages=pages
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des avis: {str(e)}"
        )


@router.get("/admin/pending", response_model=List[ReviewResponse])
@require_permissions([PermissionEnum.READ_REVIEW])
def get_pending_reviews(
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les avis en attente de modération.

    Cet endpoint retourne une liste d'avis nouvellement soumis (statut NEW)
    nécessitant une action de modération. Les résultats sont triés par date
    de création (plus anciens en premier).
    Nécessite la permission READ_REVIEW.

    Args:
        limit (int): Nombre max d'avis à retourner (1-100, défaut: 50).
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié effectuant la requête.

    Returns:
        List[ReviewResponse]: Liste des avis en attente contenant :
            - id: Identifiant unique
            - rating: Note
            - comment: Commentaire
            - created_at: Date de soumission
            - metadata: IP, user agent

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    search_params = ReviewSearch(status=ReviewStatusEnum.NEW)
    reviews, _ = ReviewService.get_reviews(
        db=db,
        search_params=search_params,
        skip=0,
        limit=limit,
        order_by="created_at",
        order_direction="asc"
    )
    return reviews


@router.get("/admin/statistics", response_model=ReviewStatisticsResponse)
@require_permissions([PermissionEnum.READ_REVIEW_STATISTICS])
def get_review_statistics(
    days: int = Query(180, ge=30, le=365, description="Nombre de jours pour les statistiques"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère des statistiques analytiques sur les avis.

    Calcule des métriques avancées sur les avis soumis dans la période spécifiée :
    - Évolution temporelle (nombre d'avis par jour/semaine/mois)
    - Répartition par note
    - Taux de modération
    - Taux de publication
    Nécessite la permission READ_REVIEW_STATISTICS.

    Args:
        days (int): Période d'analyse en jours (30-365, défaut: 180).
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié effectuant la requête.

    Returns:
        ReviewStatisticsResponse: Contient :
            - period_start: Date de début
            - period_end: Date de fin
            - total_reviews: Nombre total
            - average_rating: Note moyenne
            - status_distribution: Répartition par statut
            - timeline: Données chronologiques
            - program_distribution: Répartition par programme

    Raises:
        HTTPException:
            - 400 si la période est invalide
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 500 en cas d'erreur de calcul
    """
    try:
        return ReviewService.get_review_statistics(db, days)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des statistiques: {str(e)}"
        )


@router.get("/{review_id}", response_model=ReviewResponse)
@require_permissions([PermissionEnum.READ_REVIEW])
def get_review(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère un avis spécifique avec tous ses détails.

    Cet endpoint permet d'accéder à toutes les métadonnées d'un avis,
    y compris les informations de modération et l'historique.
    Nécessite la permission READ_REVIEW.

    Args:
        review_id (int): ID unique de l'avis.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié effectuant la requête.

    Returns:
        ReviewResponse: Objet complet contenant :
            - Détails de base (note, commentaire)
            - Métadonnées (IP, user agent)
            - Historique de modération
            - Statuts et flags
            - Relations (modérateur, auteur)

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si l'avis n'existe pas
    """
    review = ReviewService.get_review_by_id(db, review_id)
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Avis non trouvé"
        )
    return review


@router.put("/{review_id}", response_model=ReviewResponse)
@require_permissions([PermissionEnum.UPDATE_REVIEW])
def update_review(
    review_id: int,
    review_data: ReviewUpdate,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Met à jour les informations d'un avis existant.

    Permet de modifier les champs modifiables d'un avis (commentaire, note, etc.).
    L'historique des modifications est conservé.
    Nécessite la permission UPDATE_REVIEW.

    Args:
        review_id (int): ID unique de l'avis à modifier.
        review_data (ReviewUpdate): Contient :
            - rating: Nouvelle note (1-5, optionnel)
            - comment: Nouveau commentaire (optionnel)
            - program: Nouveau programme (optionnel)
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié effectuant la modification.

    Returns:
        ReviewResponse: Avis mis à jour avec les nouveaux champs.

    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si l'avis n'existe pas
    """
    review = ReviewService.update_review(db, review_id, review_data, current_user.id)
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Avis non trouvé"
        )
    return review


@router.patch("/{review_id}/moderate", response_model=ReviewResponse)
@require_permissions([PermissionEnum.MODERATE_REVIEW])
def moderate_review(
    review_id: int,
    moderation_data: ReviewModerationAction,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Effectue une action de modération sur un avis.

    Permet de changer le statut d'un avis (PUBLISHED, REJECTED, etc.)
    et d'appliquer des actions spécifiques (feature, archive, etc.).
    Nécessite la permission MODERATE_REVIEW.

    Args:
        review_id (int): ID de l'avis à modérer.
        moderation_data (ReviewModerationAction): Contient :
            - action: Type d'action (publish/reject/archive/feature)
            - rejection_reason: Raison si rejet (optionnel)
            - is_featured: Si l'avis doit être mis en avant
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Modérateur authentifié.

    Returns:
        ReviewResponse: Avis modéré avec nouveau statut.

    Raises:
        HTTPException:
            - 400 si l'action est invalide
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si l'avis n'existe pas
            - 409 si le statut est incompatible
    """
    try:
        review = ReviewService.moderate_review(
            db=db,
            review_id=review_id,
            moderation_data=moderation_data,
            reviewer_id=current_user.id
        )
        return review
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erreur lors de la modération: {str(e)}"
        )


@router.post("/admin/bulk-moderate", response_model=dict)
@require_permissions([PermissionEnum.MODERATE_REVIEW])
def bulk_moderate_reviews(
    bulk_action: ReviewBulkAction,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Modère plusieurs avis en une seule opération.

    Applique une action de modération identique à une liste d'avis.
    Optimisé pour traiter des lots importants.
    Nécessite la permission MODERATE_REVIEW.

    Args:
        bulk_action (ReviewBulkAction): Contient :
            - review_ids: Liste des IDs d'avis
            - action: Action à appliquer (publish/reject/archive)
            - rejection_reason: Raison si rejet (optionnel)
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Modérateur authentifié.

    Returns:
        dict: Résumé de l'opération contenant :
            - success_count: Nombre d'avis modérés
            - failed_count: Nombre d'échecs
            - failed_ids: IDs des avis en échec

    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si aucun avis valide
            - 500 en cas d'erreur batch
    """
    try:
        result = ReviewService.bulk_moderate_reviews(
            db=db,
            review_ids=bulk_action.review_ids,
            action=bulk_action.action,
            reviewer_id=current_user.id,
            updated_by_id=current_user.id,
            rejection_reason=bulk_action.rejection_reason
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erreur lors de la modération en lot: {str(e)}"
        )


@router.patch("/{review_id}/toggle-featured", response_model=ReviewResponse)
@require_permissions([PermissionEnum.MANAGE_REVIEW_FEATURES])
def toggle_review_featured(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Active/désactive le statut 'mis en avant' d'un avis.

    Permet de mettre en avant ou retirer des avis sélectionnés sur le site public.
    L'action est réversible et journalisée.
    Nécessite la permission MANAGE_REVIEW_FEATURES.

    Args:
        review_id (int): ID de l'avis à modifier.
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Utilisateur authentifié effectuant l'action.

    Returns:
        ReviewResponse: Avis mis à jour avec le nouveau statut is_featured.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si l'avis n'existe pas
    """
    review = ReviewService.toggle_featured(db, review_id, current_user.id)
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Avis non trouvé"
        )
    return review


@router.patch("/{review_id}/toggle-verified", response_model=ReviewResponse)
@require_permissions([PermissionEnum.MANAGE_REVIEW_FEATURES])
def toggle_review_verified(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Active ou désactive le badge 'vérifié' d'un avis.

    Cette fonction permet d'ajouter ou retirer le badge de vérification sur un avis,
    qui indique aux visiteurs que l'avis a été validé comme authentique.

    Description détaillée :
    L'ajout ou la suppression du badge de vérification est une action réversible.
    Elle permet aux modérateurs de signaler la véracité d'un avis sans altérer son contenu.

    Args:
        review_id (int): ID unique de l'avis à modifier.
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Modérateur authentifié effectuant l'action.

    Returns:
        ReviewResponse: Avis mis à jour avec le nouveau statut is_verified.

    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si les permissions sont insuffisantes
            - 404 si l'avis n'existe pas
    """
    review = ReviewService.toggle_verified(db, review_id, current_user.id)
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Avis non trouvé"
        )
    return review


@router.delete("/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
@require_permissions([PermissionEnum.DELETE_REVIEW])
def delete_review(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Supprime un avis de manière réversible (soft delete).
    
    Cette opération marque l'avis comme supprimé tout en le conservant en base
    pour des raisons d'audit et de conformité. L'avis n'est plus visible publiquement.
    Nécessite la permission DELETE_REVIEW.
    
    Args:
        review_id (int): ID unique de l'avis à supprimer.
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Utilisateur authentifié effectuant la suppression.
    
    Returns:
        None: Retourne uniquement un code HTTP 204 (No Content) en cas de succès.
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si les permissions sont insuffisantes
            - 404 si l'avis spécifié n'existe pas
    """
    success = ReviewService.delete_review(db, review_id, current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Avis non trouvé"
        )


# ===================== ACTIONS RAPIDES DE MODÉRATION (CORRIGÉES) =====================

@router.patch("/{review_id}/approve", response_model=ReviewResponse)
@require_permissions([PermissionEnum.MODERATE_REVIEW])
def approve_review(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Approuver un avis utilisateur.

    Cette fonction change le statut d'un avis en 'APPROVED', permettant sa publication.
    Seuls les modérateurs avec la permission MODERATE_REVIEW peuvent effectuer cette action.

    Args:
        review_id (int): Identifiant unique de l'avis à approuver.
        db (Session): Session SQLAlchemy pour accès à la base de données.
        current_user (User): Modérateur authentifié effectuant l'action.

    Returns:
        ReviewResponse: L'avis approuvé avec son nouveau statut.

    Raises:
        HTTPException: 
            - 400 en cas d'erreur de traitement
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si l'avis n'existe pas
    """
    moderation_data = ReviewModerationAction(status=ReviewStatusEnum.APPROVED)
    
    try:
        review = ReviewService.moderate_review(
            db=db,
            review_id=review_id,
            moderation_data=moderation_data,
            reviewer_id=current_user.id
        )
        return review
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erreur lors de l'approbation: {str(e)}"
        )


@router.patch("/{review_id}/reject", response_model=ReviewResponse)
@require_permissions([PermissionEnum.MODERATE_REVIEW])
def reject_review(
    review_id: int,
    reason: str = Query(..., description="Raison du rejet"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Rejeter un avis utilisateur avec justification.

    Cette fonction change le statut d'un avis en 'REJECTED' et enregistre la raison du rejet.
    Nécessite la permission MODERATE_REVIEW.

    Args:
        review_id (int): ID de l'avis à rejeter.
        reason (str): Raison obligatoire expliquant le rejet.
        db (Session): Session de base de données SQLAlchemy injectée.
        current_user (User): Modérateur effectuant l'action.

    Returns:
        ReviewResponse: Avis mis à jour avec statut REJECTED.

    Raises:
        HTTPException: 
            - 400 si raison manquante ou erreur de traitement
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si l'avis n'existe pas
    """
    moderation_data = ReviewModerationAction(
        status=ReviewStatusEnum.REJECTED, 
        rejection_reason=reason
    )
    
    try:
        review = ReviewService.moderate_review(
            db=db,
            review_id=review_id,
            moderation_data=moderation_data,
            reviewer_id=current_user.id
        )
        return review
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erreur lors du rejet: {str(e)}"
        )


@router.patch("/{review_id}/publish", response_model=ReviewResponse)
@require_permissions([PermissionEnum.MODERATE_REVIEW])
def publish_review(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Publier un avis précédemment approuvé.

    Cette fonction change le statut d'un avis en 'PUBLISHED', le rendant visible publiquement.
    Requiert la permission MODERATE_REVIEW.

    Args:
        review_id (int): ID de l'avis à publier.
        db (Session): Session de base de données SQLAlchemy injectée.
        current_user (User): Modérateur effectuant l'action.

    Returns:
        ReviewResponse: Avis mis à jour avec statut PUBLISHED.

    Raises:
        HTTPException: 
            - 400 si l'avis n'est pas dans un état publiable
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si l'avis n'existe pas
    """
    moderation_data = ReviewModerationAction(status=ReviewStatusEnum.PUBLISHED)
    
    try:
        review = ReviewService.moderate_review(
            db=db,
            review_id=review_id,
            moderation_data=moderation_data,
            reviewer_id=current_user.id
        )
        return review
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erreur lors de la publication: {str(e)}"
        )


@router.patch("/{review_id}/hide", response_model=ReviewResponse)
@require_permissions([PermissionEnum.MODERATE_REVIEW])
def hide_review(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Masquer un avis publié.

    Cette fonction retire un avis de la vue publique tout en conservant son historique.
    Requiert la permission MODERATE_REVIEW.

    Args:
        review_id (int): ID de l'avis à masquer.
        db (Session): Session de base de données SQLAlchemy injectée.
        current_user (User): Modérateur effectuant l'action.

    Returns:
        ReviewResponse: Avis mis à jour avec statut masqué.

    Raises:
        HTTPException: 
            - 400 si erreur de traitement
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si l'avis n'existe pas
    """
    moderation_data = ReviewModerationAction(status=ReviewStatusEnum.HIDDEN)
    
    try:
        review = ReviewService.moderate_review(
            db=db,
            review_id=review_id,
            moderation_data=moderation_data,
            reviewer_id=current_user.id
        )
        return review
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erreur lors du masquage: {str(e)}"
        )
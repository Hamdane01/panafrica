# app/schemas/v1/review.py
from pydantic import BaseModel, Field, validator, EmailStr
from datetime import datetime
from typing import Optional, List, Dict, Any, ForwardRef
from enum import Enum


class ReviewStatusEnum(str, Enum):
    """Énumération des statuts pour validation Pydantic"""
    NEW = "new"
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    PUBLISHED = "published"
    HIDDEN = "hidden"
    ARCHIVED = "archived"


class ReviewBase(BaseModel):
    """Schéma de base pour les avis"""
    name: str = Field(..., min_length=1, max_length=100, description="Nom de la personne")
    email: Optional[EmailStr] = Field(None, description="Email de la personne (optionnel)")
    rating: int = Field(..., ge=1, le=5, description="Note de 1 à 5 étoiles")
    comment: str = Field(..., min_length=10, max_length=1000, description="Commentaire de l'avis")
    program: Optional[str] = Field(None, max_length=100, description="Programme ou service évalué")

    @validator('comment')
    def validate_comment(cls, v):
        if v and len(v.strip()) < 10:
            raise ValueError('Le commentaire doit contenir au moins 10 caractères')
        return v.strip() if v else v

    @validator('name')
    def validate_name(cls, v):
        if v:
            return v.strip()
        return v


class ReviewCreate(ReviewBase):
    """Schéma pour la création d'un avis"""
    ip_address: Optional[str] = Field(None, max_length=45)
    user_agent: Optional[str] = Field(None, max_length=500)

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Marie Dupont",
                "email": "marie.dupont@example.com",
                "rating": 5,
                "comment": "Excellent service, je recommande vivement cette école !",
                "program": "Master en Informatique"
            }
        }


class ReviewUpdate(BaseModel):
    """Schéma pour la mise à jour d'un avis"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    rating: Optional[int] = Field(None, ge=1, le=5)
    comment: Optional[str] = Field(None, min_length=10, max_length=1000)
    program: Optional[str] = Field(None, max_length=100)
    is_featured: Optional[bool] = None
    is_verified: Optional[bool] = None

    @validator('comment')
    def validate_comment(cls, v):
        if v is not None and len(v.strip()) < 10:
            raise ValueError('Le commentaire doit contenir au moins 10 caractères')
        return v.strip() if v else v


class ReviewModerationAction(BaseModel):
    """Schéma pour les actions de modération"""
    status: ReviewStatusEnum
    rejection_reason: Optional[str] = Field(None, max_length=500)

    @validator('rejection_reason')
    def validate_rejection_reason(cls, v, values):
        if values.get('status') == ReviewStatusEnum.REJECTED and not v:
            raise ValueError('Une raison de rejet est requise pour rejeter un avis')
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "status": "approved",
                "rejection_reason": None
            }
        }


class ReviewStatusUpdate(BaseModel):
    """Schéma pour la mise à jour du statut uniquement"""
    status: ReviewStatusEnum


class ReviewSearch(BaseModel):
    """Schéma pour la recherche d'avis"""
    status: Optional[ReviewStatusEnum] = None
    rating: Optional[int] = Field(None, ge=1, le=5)
    is_featured: Optional[bool] = None
    is_verified: Optional[bool] = None
    is_active: Optional[bool] = None
    program: Optional[str] = None
    name: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "status": "published",
                "rating": 5,
                "is_featured": True,
                "date_from": "2024-01-01T00:00:00",
                "date_to": "2024-12-31T23:59:59"
            }
        }


# Forward reference pour éviter les imports circulaires
UserRef = ForwardRef('User')

class ReviewResponse(ReviewBase):
    """Schéma de réponse pour un avis complet"""
    id: int
    status: ReviewStatusEnum
    rejection_reason: Optional[str] = None
    is_verified: bool
    is_featured: bool
    is_active: bool
    ip_address: Optional[str] = None
    
    # Métadonnées de modération SIMPLIFIÉES
    reviewed_by_id: Optional[int] = None
    reviewed_by_name: Optional[str] = None  # Juste le nom au lieu de l'objet complet
    reviewed_at: Optional[datetime] = None
    updated_by_id: Optional[int] = None
    updated_by_name: Optional[str] = None   # Juste le nom au lieu de l'objet complet
    published_at: Optional[datetime] = None
    archived_at: Optional[datetime] = None
    
    # Timestamps
    created_at: datetime
    updated_at: datetime
    
    # Propriétés calculées
    is_displayable: bool
    awaiting_moderation: bool
    is_moderated: bool
    stars_display: str
    display_name: str

    class Config:
        from_attributes = True

class ReviewPublicResponse(BaseModel):
    """Schéma de réponse publique (pour le site vitrine)"""
    id: int
    name: str
    rating: int
    comment: str
    program: Optional[str] = None
    is_verified: bool
    is_featured: bool
    published_at: Optional[datetime] = None
    stars_display: str
    display_name: str

    class Config:
        from_attributes = True


class ReviewSummary(BaseModel):
    """Schéma pour le résumé des avis"""
    total_reviews: int
    average_rating: float
    rating_distribution: Dict[str, int]
    published_count: int
    pending_moderation_count: int
    featured_count: int
    verified_count: int

    class Config:
        json_schema_extra = {
            "example": {
                "total_reviews": 150,
                "average_rating": 4.3,
                "rating_distribution": {"1": 2, "2": 5, "3": 20, "4": 45, "5": 78},
                "published_count": 120,
                "pending_moderation_count": 15,
                "featured_count": 25,
                "verified_count": 95
            }
        }


# ===================== NOUVEAUX SCHÉMAS POUR LES STATISTIQUES DÉTAILLÉES =====================

class ReviewSummaryStats(BaseModel):
    """Résumé des statistiques des avis pour les statistiques détaillées"""
    total_reviews: int
    average_rating: float
    rating_distribution: Dict[str, int]
    published_count: int
    pending_moderation_count: int
    featured_count: int
    verified_count: int

    class Config:
        from_attributes = True


class MonthlyTrend(BaseModel):
    """Tendance mensuelle des avis"""
    month: str = Field(..., description="Format: YYYY-MM")
    count: int = Field(..., ge=0)
    avg_rating: float = Field(..., ge=0, le=5)

    class Config:
        json_schema_extra = {
            "example": {
                "month": "2025-03",
                "count": 18,
                "avg_rating": 4.4
            }
        }


class TopProgram(BaseModel):
    """Programme populaire"""
    program: str
    count: int = Field(..., ge=0)
    avg_rating: float = Field(..., ge=0, le=5)

    class Config:
        json_schema_extra = {
            "example": {
                "program": "Master en Informatique",
                "count": 35,
                "avg_rating": 4.6
            }
        }


class ModerationMetrics(BaseModel):
    """Métriques de modération"""
    avg_moderation_time_hours: float = Field(..., ge=0)
    approval_rate: float = Field(..., ge=0, le=100)
    rejection_rate: float = Field(..., ge=0, le=100)

    class Config:
        json_schema_extra = {
            "example": {
                "avg_moderation_time_hours": 24.5,
                "approval_rate": 85.2,
                "rejection_rate": 14.8
            }
        }


class RecentReviewSummary(BaseModel):
    """Résumé d'un avis récent pour les statistiques"""
    id: int
    name: str
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None
    program: Optional[str] = None
    is_featured: bool
    is_verified: bool
    status: Optional[str] = None
    created_at: Optional[datetime] = None
    published_at: Optional[datetime] = None
    reviewed_at: Optional[datetime] = None

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 123,
                "name": "Marie Dupont",
                "rating": 5,
                "comment": "Excellent service...",
                "program": "Master en Informatique",
                "is_featured": True,
                "is_verified": True,
                "status": "published",
                "created_at": "2025-03-15T10:30:00",
                "published_at": "2025-03-15T14:20:00",
                "reviewed_at": "2025-03-15T14:15:00"
            }
        }


class ReviewStatisticsResponse(BaseModel):
    """Réponse complète pour les statistiques détaillées des avis"""
    summary: ReviewSummaryStats
    monthly_trend: List[MonthlyTrend]
    top_programs: List[TopProgram]
    moderation_metrics: ModerationMetrics
    recent_reviews: List[RecentReviewSummary]

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "summary": {
                    "total_reviews": 150,
                    "average_rating": 4.3,
                    "rating_distribution": {"1": 2, "2": 5, "3": 20, "4": 45, "5": 78},
                    "published_count": 120,
                    "pending_moderation_count": 15,
                    "featured_count": 25,
                    "verified_count": 95
                },
                "monthly_trend": [
                    {"month": "2025-01", "count": 12, "avg_rating": 4.2},
                    {"month": "2025-02", "count": 18, "avg_rating": 4.4},
                    {"month": "2025-03", "count": 22, "avg_rating": 4.5}
                ],
                "top_programs": [
                    {"program": "Master en Informatique", "count": 35, "avg_rating": 4.6},
                    {"program": "MBA", "count": 28, "avg_rating": 4.3},
                    {"program": "Licence en Commerce", "count": 22, "avg_rating": 4.1}
                ],
                "moderation_metrics": {
                    "avg_moderation_time_hours": 24.5,
                    "approval_rate": 85.2,
                    "rejection_rate": 14.8
                },
                "recent_reviews": []
            }
        }


# ===================== SCHÉMAS EXISTANTS =====================

class ReviewStatistics(BaseModel):
    """Schéma pour les statistiques détaillées des avis (ancien - deprecated)"""
    summary: ReviewSummary
    monthly_trend: List[Dict[str, Any]]
    top_programs: List[Dict[str, Any]]
    moderation_metrics: Dict[str, Any]
    recent_reviews: List[ReviewPublicResponse]

    class Config:
        json_schema_extra = {
            "example": {
                "summary": {
                    "total_reviews": 150,
                    "average_rating": 4.3,
                    "rating_distribution": {"1": 2, "2": 5, "3": 20, "4": 45, "5": 78},
                    "published_count": 120,
                    "pending_moderation_count": 15,
                    "featured_count": 25,
                    "verified_count": 95
                },
                "monthly_trend": [
                    {"month": "2024-01", "count": 12, "avg_rating": 4.2},
                    {"month": "2024-02", "count": 18, "avg_rating": 4.4}
                ],
                "top_programs": [
                    {"program": "Master en Informatique", "count": 35, "avg_rating": 4.6},
                    {"program": "MBA", "count": 28, "avg_rating": 4.3}
                ]
            }
        }


class ReviewBulkAction(BaseModel):
    """Schéma pour les actions en lot"""
    review_ids: List[int] = Field(..., min_items=1)
    action: str = Field(..., description="Action à effectuer: approved, rejected, published, hidden, archived")
    rejection_reason: Optional[str] = None

    @validator('action')
    def validate_action(cls, v):
        valid_actions = ["approved", "rejected", "published", "hidden", "archived"]
        if v not in valid_actions:
            raise ValueError(f'Action doit être une de: {", ".join(valid_actions)}')
        return v

    @validator('rejection_reason')
    def validate_rejection_reason(cls, v, values):
        if values.get('action') == 'rejected' and not v:
            raise ValueError('Une raison de rejet est requise pour rejeter des avis')
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "review_ids": [1, 2, 3],
                "action": "approved",
                "rejection_reason": None
            }
        }


class ReviewPaginatedResponse(BaseModel):
    """Schéma pour les réponses paginées"""
    items: List[ReviewResponse]
    total: int
    page: int
    size: int
    pages: int

    class Config:
        json_schema_extra = {
            "example": {
                "items": [],
                "total": 150,
                "page": 1,
                "size": 20,
                "pages": 8
            }
        }


# Résolution des forward references après la définition de tous les modèles
try:
    from app.schemas.v1.user import User
    ReviewResponse.model_rebuild()
except ImportError:
    # Si l'import échoue, on continue sans la relation User
    pass
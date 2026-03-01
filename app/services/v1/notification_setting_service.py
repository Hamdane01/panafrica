# app/services/v1/review_service.py
from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session
from app.models.v1.notification_setting import NotificationSetting as NotificationSettingModel
from app.models.v1.notification_setting_user import NotificationSettingUser as NotificationSettingUserModel
# from app.models.v1.action_history import ActionType,Entity
# from app.services.v1 import action_history_service
from app.schemas.v1 import notification_setting_user as notification_setting_user_schemas
from app.schemas.v1 import notification_setting as notification_setting_schemas
from app.schemas.v1 import user as user_schemas
from typing import Optional
from fastapi.encoders import jsonable_encoder
from sqlalchemy.sql import func
from sqlalchemy import func, and_, or_, desc, asc, extract
from fastapi import HTTPException
from datetime import datetime, timedelta

from app.models.v1.review import Review, ReviewStatus
from app.schemas.v1.review import (
    ReviewCreate, ReviewUpdate, ReviewModerationAction, 
    ReviewSearch, ReviewSummary, ReviewStatistics
)

def get_all_notification_settings(db: Session, current_user: Optional[user_schemas.User]=None):

    notification_settings = db.query( NotificationSettingModel).all()
    
    # action_history_service.create_action_history(
    #     db=db,
    #     action_type=ActionType.view,
    #     entity=Entity.notification_setting,
    #     entity_id=None,
    #     user_id=current_user.id,
    # )
    return notification_settings


def get_user_notification_settings(db: Session, current_user: Optional[user_schemas.User]=None):

    notificationSettings = (
        db.query(
           NotificationSettingModel
        )
        .all()
    )
    return notificationSettings

def get_student_notification_settings(db: Session, student_id: int):

    settings = (
         db.query(
           NotificationSettingModel,
           NotificationSettingModel.id.label("notification_setting_id"),
            func.coalesce(NotificationSettingUserModel.enable_email, NotificationSettingModel.default_enable_email).label("enable_email"),
            func.coalesce(NotificationSettingUserModel.enable_sms, NotificationSettingModel.default_enable_sms).label("enable_sms"),
            func.coalesce(NotificationSettingUserModel.enable_push, NotificationSettingModel.default_enable_push).label("enable_push"),
        )
        .outerjoin(
            NotificationSettingUserModel,
            NotificationSettingUserModel.notification_setting_id == NotificationSettingModel.id,
        )
        .filter(
            (NotificationSettingUserModel.student_id == student_id)
             | (NotificationSettingUserModel.student_id.is_(None))
        )
        .all()
    )

    response = [
    {
        "id": None if not hasattr(setting, "NotificationSettingUserModel") else setting.NotificationSettingUserModel.id,
        "notification_setting_id": setting.notification_setting_id,
        "enable_email": setting.enable_email,
        "enable_sms": setting.enable_sms,
        "enable_push": setting.enable_push,
        "notification_setting": setting.NotificationSetting
        
    }
    for setting in settings
    ]
    
    return response

def update_notification_settings(
    db: Session,settings: list[notification_setting_schemas.NotificationSetting], current_user: Optional[user_schemas.User]=None
):
    for setting in settings:
        db_setting = (
            db.query(NotificationSettingModel)
            .filter(
                NotificationSettingModel.id == setting.id,
            )
            .first()
        )
        
        # data_before = jsonable_encoder(notification_setting_schemas.NotificationSetting.model_validate(db_setting).dict())

        if db_setting:
            # Update existing setting
            db_setting.default_enable_email = setting.default_enable_email
            db_setting.default_enable_sms = setting.default_enable_sms
            db_setting.default_enable_push = setting.default_enable_push
        

        db.commit()
        
        # action_history_service.create_action_history(
        #     db=db,
        #     action_type=ActionType.update,
        #     entity=Entity.notification_setting,
        #     entity_id=db_setting.id,
        #     user_id=current_user.id,
        #     data_before=data_before,
        #     data_after=jsonable_encoder(notification_setting_schemas.NotificationSetting.model_validate(db_setting).dict()),
        # )
    return get_all_notification_settings(db, current_user=current_user)

def update_user_notification_settings(
    db: Session,settings: list[notification_setting_user_schemas.NotificationSettingUser], current_user: Optional[user_schemas.User]=None
):
    for setting in settings:
        db_setting = (
            db.query(NotificationSettingUserModel)
            .filter(
                NotificationSettingUserModel.user_id == current_user.id,
                NotificationSettingUserModel.notification_setting_id == setting.notification_setting_id,
            )
            .first()
        )
        if db_setting:
            # Update existing setting
            db_setting.enable_email = setting.enable_email
            db_setting.enable_sms = setting.enable_sms
            db_setting.enable_push = setting.enable_push
        else:
            # Create new setting
            db_setting = NotificationSettingUserModel(
                user_id=current_user.id,
                notification_setting_id=setting.notification_setting_id,
                enable_email=setting.enable_email,
                enable_sms=setting.enable_sms,
                enable_push=setting.enable_push,
            )
            db.add(db_setting)

    db.commit()
    return get_user_notification_settings(db, current_user)



class ReviewService:
    """Service pour la gestion des avis"""
    

    @staticmethod
    def create_review(db: Session, review_data: ReviewCreate) -> Review:
        """Créer un nouvel avis"""
        review = Review(
            name=review_data.name,
            email=review_data.email,
            rating=review_data.rating,
            comment=review_data.comment,
            program=review_data.program,
            ip_address=review_data.ip_address,
            user_agent=review_data.user_agent,
            status=ReviewStatus.NEW
        )
        

        db.add(review)
        db.commit()
        db.refresh(review)
        return review
    
    @staticmethod
    def get_review_by_id(db: Session, review_id: int) -> Optional[Review]:
        """Récupérer un avis par son ID"""
        return db.query(Review).filter(Review.id == review_id).first()
    
    @staticmethod
    def get_reviews(
        db: Session, 
        search_params: ReviewSearch, 
        skip: int = 0, 
        limit: int = 20,
        order_by: str = "created_at",
        order_direction: str = "desc"
    ) -> Tuple[List[Review], int]:
        """Récupérer les avis avec filtres et pagination"""
        query = db.query(Review)
        
        # Appliquer les filtres
        if search_params.status:
            # Convertir l'enum en string pour la comparaison
            status_value = search_params.status.value if hasattr(search_params.status, 'value') else search_params.status
            query = query.filter(Review.status == status_value)
        
        if search_params.rating:
            query = query.filter(Review.rating == search_params.rating)
        
        if search_params.is_featured is not None:
            query = query.filter(Review.is_featured == search_params.is_featured)
        
        if search_params.is_verified is not None:
            query = query.filter(Review.is_verified == search_params.is_verified)
        
        if search_params.is_active is not None:
            query = query.filter(Review.is_active == search_params.is_active)
        
        if search_params.program:
            query = query.filter(Review.program.ilike(f"%{search_params.program}%"))
        
        if search_params.name:
            query = query.filter(Review.name.ilike(f"%{search_params.name}%"))
        
        if search_params.date_from:
            query = query.filter(Review.created_at >= search_params.date_from)
        
        if search_params.date_to:
            query = query.filter(Review.created_at <= search_params.date_to)
        
        # Compter le total avant pagination
        total = query.count()
        
        # Appliquer l'ordre
        order_column = getattr(Review, order_by, Review.created_at)
        if order_direction.lower() == "desc":
            query = query.order_by(desc(order_column))
        else:
            query = query.order_by(asc(order_column))
        
        # Appliquer la pagination
        reviews = query.offset(skip).limit(limit).all()
        
        return reviews, total
    
    @staticmethod
    def get_published_reviews(
        db: Session, 
        skip: int = 0, 
        limit: int = 10,
        featured_only: bool = False
    ) -> List[Review]:
        """Récupérer les avis publiés pour affichage public"""
        query = db.query(Review).filter(
            Review.status == ReviewStatus.PUBLISHED,
            Review.is_active == True
        )
        
        if featured_only:
            query = query.filter(Review.is_featured == True)
        
        return query.order_by(desc(Review.published_at)).offset(skip).limit(limit).all()
    
    @staticmethod
    def update_review(db: Session, review_id: int, review_data: ReviewUpdate, current_user_id: int) -> Optional[Review]:
        """Mettre à jour un avis"""
        review = db.query(Review).filter(Review.id == review_id).first()
        if not review:
            return None
        
        update_data = review_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(review, field, value)
        
        # Tracer qui a modifié l'avis
        review.updated_by_id = current_user_id
        
        db.commit()
        db.refresh(review)
        return review
    
    @staticmethod
    def moderate_review(
        db: Session, 
        review_id: int, 
        moderation_data: ReviewModerationAction,
        reviewer_id: int
    ) -> Optional[Review]:
        """Modérer un avis (approuver, rejeter, etc.)"""
        review = db.query(Review).filter(Review.id == review_id).first()
        if not review:
            raise HTTPException(status_code=404, detail="Avis non trouvé")
        
        try:
            if moderation_data.status.value == "approved":
                review.approve(reviewed_by_id=reviewer_id)
            elif moderation_data.status.value == "rejected":
                review.reject(
                    reason=moderation_data.rejection_reason,
                    reviewed_by_id=reviewer_id
                )
            elif moderation_data.status.value == "published":
                if review.status != ReviewStatus.APPROVED:
                    review.approve(reviewed_by_id=reviewer_id)
                review.publish()
            elif moderation_data.status.value == "hidden":
                review.hide()
            elif moderation_data.status.value == "archived":
                review.archive()
            elif moderation_data.status.value == "pending":
                review.mark_as_pending(reviewed_by_id=reviewer_id)
            
            db.commit()
            db.refresh(review)
            return review
            
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @staticmethod
    def bulk_moderate_reviews(
        db: Session,
        review_ids: List[int],
        action: str,  # Changé de ReviewStatus à str car on reçoit une string du frontend
        reviewer_id: int,
        rejection_reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """Modérer plusieurs avis en lot"""
        reviews = db.query(Review).filter(Review.id.in_(review_ids)).all()
        
        if not reviews:
            raise HTTPException(status_code=404, detail="Aucun avis trouvé")
        
        success_count = 0
        errors = []
        
        for review in reviews:
            try:
                if action == "approved":
                    review.approve(reviewed_by_id=reviewer_id)
                elif action == "rejected":
                    review.reject(reason=rejection_reason, reviewed_by_id=reviewer_id)
                elif action == "published":
                    if review.status != ReviewStatus.APPROVED:
                        review.approve(reviewed_by_id=reviewer_id)
                    review.publish()
                elif action == "hidden":
                    review.hide()
                elif action == "archived":
                    review.archive()
                
                success_count += 1
                
            except ValueError as e:
                errors.append({
                    "review_id": review.id,
                    "error": str(e)
                })
        
        db.commit()
        
        return {
            "success_count": success_count,
            "total_processed": len(reviews),
            "errors": errors
        }
    
    @staticmethod
    def delete_review(db: Session, review_id: int, current_user_id: int) -> bool:
        """Supprimer un avis (soft delete)"""
        review = db.query(Review).filter(Review.id == review_id).first()
        if not review:
            return False
        
        review.is_active = False
        review.status = ReviewStatus.ARCHIVED
        review.archived_at = datetime.utcnow()
        # Tracer qui a supprimé l'avis
        review.updated_by_id = current_user_id
        
        db.commit()
        return True
    
    @staticmethod
    def get_review_summary(db: Session) -> ReviewSummary:
        """Obtenir un résumé des statistiques des avis"""
        # Total des avis
        total_reviews = db.query(func.count(Review.id)).filter(Review.is_active == True).scalar()
        
        # Note moyenne
        avg_rating = db.query(func.avg(Review.rating)).filter(
            Review.is_active == True,
            Review.status == ReviewStatus.PUBLISHED
        ).scalar() or 0.0
        
        # Distribution des notes
        rating_distribution = {}
        for i in range(1, 6):
            count = db.query(func.count(Review.id)).filter(
                Review.is_active == True,
                Review.status == ReviewStatus.PUBLISHED,
                Review.rating == i
            ).scalar() or 0
            rating_distribution[str(i)] = count
        
        # Compteurs par statut
        published_count = db.query(func.count(Review.id)).filter(
            Review.is_active == True,
            Review.status == ReviewStatus.PUBLISHED
        ).scalar()
        
        pending_moderation_count = db.query(func.count(Review.id)).filter(
            Review.is_active == True,
            Review.status.in_([ReviewStatus.NEW, ReviewStatus.PENDING])
        ).scalar()
        
        featured_count = db.query(func.count(Review.id)).filter(
            Review.is_active == True,
            Review.is_featured == True
        ).scalar()
        
        verified_count = db.query(func.count(Review.id)).filter(
            Review.is_active == True,
            Review.is_verified == True
        ).scalar()
        
        return ReviewSummary(
            total_reviews=total_reviews,
            average_rating=round(avg_rating, 2),
            rating_distribution=rating_distribution,
            published_count=published_count,
            pending_moderation_count=pending_moderation_count,
            featured_count=featured_count,
            verified_count=verified_count
        )
    
    @staticmethod
    def get_review_statistics(db: Session, days: int = 180) -> Dict[str, Any]:
        """Obtenir des statistiques détaillées des avis"""
        # Résumé de base
        summary = ReviewService.get_review_summary(db)
        
        # Tendance mensuelle
        cutoff_date = datetime.now() - timedelta(days=days)
        monthly_stats = db.query(
            extract('year', Review.created_at).label('year'),
            extract('month', Review.created_at).label('month'),
            func.count(Review.id).label('count'),
            func.avg(Review.rating).label('avg_rating')
        ).filter(
            Review.is_active == True,
            Review.created_at >= cutoff_date
        ).group_by(
            extract('year', Review.created_at),
            extract('month', Review.created_at)
        ).order_by(
            extract('year', Review.created_at),
            extract('month', Review.created_at)
        ).all()
        
        monthly_trend = []
        for stat in monthly_stats:
            monthly_trend.append({
                "month": f"{int(stat.year)}-{int(stat.month):02d}",
                "count": stat.count,
                "avg_rating": round(stat.avg_rating, 2) if stat.avg_rating else 0
            })
        
        # Top programmes
        top_programs = db.query(
            Review.program,
            func.count(Review.id).label('count'),
            func.avg(Review.rating).label('avg_rating')
        ).filter(
            Review.is_active == True,
            Review.status == ReviewStatus.PUBLISHED,
            Review.program.isnot(None)
        ).group_by(Review.program).order_by(
            desc(func.count(Review.id))
        ).limit(10).all()
        
        top_programs_data = []
        for program in top_programs:
            top_programs_data.append({
                "program": program.program,
                "count": program.count,
                "avg_rating": round(program.avg_rating, 2) if program.avg_rating else 0
            })
        
        # Métriques de modération
        moderation_metrics = {
            "avg_moderation_time_hours": ReviewService._get_avg_moderation_time(db),
            "approval_rate": ReviewService._get_approval_rate(db),
            "rejection_rate": ReviewService._get_rejection_rate(db)
        }
        
        # Avis récents
        recent_reviews = db.query(Review).filter(
            Review.is_active == True,
            Review.status == ReviewStatus.PUBLISHED
        ).order_by(desc(Review.published_at)).limit(5).all()
        
        return {
            "summary": summary,
            "monthly_trend": monthly_trend,
            "top_programs": top_programs_data,
            "moderation_metrics": moderation_metrics,
            "recent_reviews": recent_reviews
        }
    
    @staticmethod
    def _get_avg_moderation_time(db: Session) -> float:
        """Calculer le temps moyen de modération en heures"""
        moderated_reviews = db.query(Review).filter(
            Review.reviewed_at.isnot(None),
            Review.created_at.isnot(None)
        ).all()
        
        if not moderated_reviews:
            return 0.0
        
        total_hours = 0
        for review in moderated_reviews:
            delta = review.reviewed_at - review.created_at
            total_hours += delta.total_seconds() / 3600
        
        return round(total_hours / len(moderated_reviews), 2)
    
    @staticmethod
    def _get_approval_rate(db: Session) -> float:
        """Calculer le taux d'approbation"""
        total_moderated = db.query(func.count(Review.id)).filter(
            Review.status.in_([
                ReviewStatus.APPROVED, 
                ReviewStatus.REJECTED, 
                ReviewStatus.PUBLISHED, 
                ReviewStatus.HIDDEN
            ])
        ).scalar()
        
        if total_moderated == 0:
            return 0.0
        
        approved = db.query(func.count(Review.id)).filter(
            Review.status.in_([
                ReviewStatus.APPROVED, 
                ReviewStatus.PUBLISHED, 
                ReviewStatus.HIDDEN
            ])
        ).scalar()
        
        return round((approved / total_moderated) * 100, 2)
    
    @staticmethod
    def _get_rejection_rate(db: Session) -> float:
        """Calculer le taux de rejet"""
        total_moderated = db.query(func.count(Review.id)).filter(
            Review.status.in_([
                ReviewStatus.APPROVED, 
                ReviewStatus.REJECTED, 
                ReviewStatus.PUBLISHED, 
                ReviewStatus.HIDDEN
            ])
        ).scalar()
        
        if total_moderated == 0:
            return 0.0
        
        rejected = db.query(func.count(Review.id)).filter(
            Review.status == ReviewStatus.REJECTED
        ).scalar()
        
        return round((rejected / total_moderated) * 100, 2)
    
    @staticmethod
    def toggle_featured(db: Session, review_id: int, current_user_id: int) -> Optional[Review]:
        """Basculer le statut "mis en avant" d'un avis"""
        review = db.query(Review).filter(Review.id == review_id).first()
        if not review:
            return None
        
        review.is_featured = not review.is_featured
        # Tracer qui a modifié le statut featured
        review.updated_by_id = current_user_id
        
        db.commit()
        db.refresh(review)
        return review
    
    @staticmethod
    def toggle_verified(db: Session, review_id: int, current_user_id: int) -> Optional[Review]:
        """Basculer le statut "vérifié" d'un avis"""
        review = db.query(Review).filter(Review.id == review_id).first()
        if not review:
            return None
        
        review.is_verified = not review.is_verified
        # Tracer qui a modifié le statut verified
        review.updated_by_id = current_user_id
        
        db.commit()
        db.refresh(review)
        return review
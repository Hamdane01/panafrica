from sqlalchemy.orm import Session
from app.models.v1.student_filiere import StudentFiliere as StudentFiliereModel, ApplicationStatus
from app.models.v1.filiere_school_site_session import FiliereSchoolSiteSession as FiliereSchoolSiteSessionModel
from app.models.v1.school_site import SchoolSite as SchoolSiteModel
from app.models.v1.rating import Rating as RatingModel
from typing import Optional


def check_student_valid_enrollment(db: Session, student_id: int, school_site_id: int) -> bool:
    """
    Vérifie si un étudiant a une inscription valide et acceptée dans un site d'école donné.
    
    Une inscription est considérée comme valide si l'étudiant a au moins une candidature
    avec le statut 'accepted' ou 'enrolled' dans le site d'école spécifié.
    
    Args:
        db (Session): Session de base de données SQLAlchemy
        student_id (int): Identifiant de l'étudiant
        school_site_id (int): Identifiant du site d'école
        
    Returns:
        bool: True si l'étudiant a une inscription valide, False sinon
        
    Examples:
        >>> check_student_valid_enrollment(db, 123, 456)
        True  # L'étudiant 123 a une inscription acceptée dans le site 456
        
        >>> check_student_valid_enrollment(db, 789, 456) 
        False  # L'étudiant 789 n'a pas d'inscription valide dans le site 456
    """
    try:
        # Requête pour vérifier l'existence d'une inscription valide
        valid_enrollment = db.query(StudentFiliereModel).join(
            FiliereSchoolSiteSessionModel,
            StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
        ).join(
            SchoolSiteModel,
            FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
        ).filter(
            StudentFiliereModel.student_id == student_id,
            SchoolSiteModel.id == school_site_id,
            StudentFiliereModel.status.in_([
                ApplicationStatus.accepted,
                ApplicationStatus.enrolled
            ])
        ).first()
        
        return valid_enrollment is not None
        
    except Exception as e:
        # En cas d'erreur de base de données, retourner False pour sécurité
        return False


def check_student_enrollment_with_details(db: Session, student_id: int, school_site_id: int) -> dict:
    """
    Vérifie l'inscription d'un étudiant avec des détails supplémentaires.
    
    Cette fonction fournit plus d'informations sur le statut d'inscription
    de l'étudiant dans le site d'école spécifié, incluant les informations de review.
    
    Args:
        db (Session): Session de base de données SQLAlchemy
        student_id (int): Identifiant de l'étudiant
        school_site_id (int): Identifiant du site d'école
        
    Returns:
        dict: Dictionnaire contenant les informations d'inscription avec:
            - has_valid_enrollment (bool): Si l'étudiant a une inscription valide
            - enrollment_status (str): Le statut d'inscription le plus récent
            - total_applications (int): Nombre total de candidatures
            - accepted_count (int): Nombre de candidatures acceptées
            - enrolled_count (int): Nombre d'inscriptions finalisées
            - is_reviewed (bool): Si l'étudiant a déjà donné une review (seulement si has_valid_enrollment=True)
            - review (dict|None): Les détails de la review si elle existe
    """
    try:
        # Récupérer toutes les candidatures de l'étudiant pour ce site
        enrollments = db.query(StudentFiliereModel).join(
            FiliereSchoolSiteSessionModel,
            StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
        ).join(
            SchoolSiteModel,
            FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
        ).filter(
            StudentFiliereModel.student_id == student_id,
            SchoolSiteModel.id == school_site_id
        ).all()
        
        if not enrollments:
            return {
                "has_valid_enrollment": False,
                "enrollment_status": None,
                "total_applications": 0,
                "accepted_count": 0,
                "enrolled_count": 0,
                "is_reviewed": False,
                "review": None
            }
        
        # Compter les différents statuts
        total_applications = len(enrollments)
        accepted_count = sum(1 for e in enrollments if e.status == ApplicationStatus.accepted)
        enrolled_count = sum(1 for e in enrollments if e.status == ApplicationStatus.enrolled)
        
        # Déterminer s'il y a une inscription valide
        has_valid_enrollment = any(
            e.status in [ApplicationStatus.accepted, ApplicationStatus.enrolled] 
            for e in enrollments
        )
        
        # Obtenir le statut le plus récent (le plus prioritaire)
        status_priority = {
            ApplicationStatus.enrolled: 1,
            ApplicationStatus.accepted: 2,
            ApplicationStatus.validated: 3,
            ApplicationStatus.pending: 4,
            ApplicationStatus.rejected: 5,
            ApplicationStatus.invalidated: 6,
            ApplicationStatus.canceled: 7
        }
        
        current_status = min(enrollments, key=lambda x: status_priority.get(x.status, 999)).status
        
        # Initialiser les variables de review
        is_reviewed = False
        review_data = None
        
        # Vérifier la review seulement si l'inscription est valide
        if has_valid_enrollment:
            existing_review = db.query(RatingModel).filter(
                RatingModel.student_id == student_id,
                RatingModel.school_site_id == school_site_id
            ).first()
            
            if existing_review:
                is_reviewed = True
                review_data = {
                    "id": existing_review.id,
                    "rating": existing_review.rating,
                    "comment": existing_review.comment,
                    "is_active": existing_review.is_active,
                    "created_at": existing_review.created_at.isoformat() if existing_review.created_at else None,
                    "updated_at": existing_review.updated_at.isoformat() if existing_review.updated_at else None
                }
        
        return {
            "has_valid_enrollment": has_valid_enrollment,
            "enrollment_status": current_status.value if current_status else None,
            "total_applications": total_applications,
            "accepted_count": accepted_count,
            "enrolled_count": enrolled_count,
            "is_reviewed": is_reviewed,
            "review": review_data
        }
        
    except Exception as e:
        return {
            "has_valid_enrollment": False,
            "enrollment_status": "error",
            "total_applications": 0,
            "accepted_count": 0,
            "enrolled_count": 0,
            "is_reviewed": False,
            "review": None,
            "error": str(e)
        }


def check_student_enrollment_by_session(db: Session, student_id: int, school_site_id: int, session_id: Optional[int] = None) -> bool:
    """
    Vérifie si un étudiant a une inscription valide dans un site d'école pour une session spécifique.
    
    Args:
        db (Session): Session de base de données SQLAlchemy
        student_id (int): Identifiant de l'étudiant
        school_site_id (int): Identifiant du site d'école
        session_id (Optional[int]): Identifiant de la session académique (optionnel)
        
    Returns:
        bool: True si l'étudiant a une inscription valide, False sinon
    """
    try:
        query = db.query(StudentFiliereModel).join(
            FiliereSchoolSiteSessionModel,
            StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
        ).join(
            SchoolSiteModel,
            FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
        ).filter(
            StudentFiliereModel.student_id == student_id,
            SchoolSiteModel.id == school_site_id,
            StudentFiliereModel.status.in_([
                ApplicationStatus.accepted,
                ApplicationStatus.enrolled
            ])
        )
        
        # Ajouter le filtre de session si spécifié
        if session_id is not None:
            query = query.filter(FiliereSchoolSiteSessionModel.session_id == session_id)
        
        valid_enrollment = query.first()
        return valid_enrollment is not None
        
    except Exception as e:
        return False


def get_student_review_for_school_site(db: Session, student_id: int, school_site_id: int) -> Optional[dict]:
    """
    Récupère la review d'un étudiant pour un site d'école spécifique.
    
    Args:
        db (Session): Session de base de données SQLAlchemy
        student_id (int): Identifiant de l'étudiant
        school_site_id (int): Identifiant du site d'école
        
    Returns:
        Optional[dict]: Les détails de la review si elle existe, None sinon
    """
    try:
        review = db.query(RatingModel).filter(
            RatingModel.student_id == student_id,
            RatingModel.school_site_id == school_site_id
        ).first()
        
        if review:
            return {
                "id": review.id,
                "rating": review.rating,
                "comment": review.comment,
                "is_active": review.is_active,
                "created_at": review.created_at.isoformat() if review.created_at else None,
                "updated_at": review.updated_at.isoformat() if review.updated_at else None
            }
        
        return None
        
    except Exception as e:
        return None
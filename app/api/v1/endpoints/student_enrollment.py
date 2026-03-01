from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.services.v1.student_enrollment_service import (
    check_student_valid_enrollment,
    check_student_enrollment_with_details,
    check_student_enrollment_by_session,
    get_student_review_for_school_site
)
from app.utils.database import get_db
from app.schemas.v1 import student as student_schemas
from app.schemas.v1 import student_enrollment as student_enrollment_schemas
from app.utils.auth import get_current_student

router = APIRouter(prefix="/student_enrollment")


@router.get(
    "/validate/{school_site_id}",
    response_model=student_enrollment_schemas.EnrollmentValidationResponse,
    summary="Valider l'inscription d'un étudiant",
    description="Vérifie si un étudiant a une inscription valide (acceptée ou inscrite) dans un site d'école donné, et retourne les informations de review si applicable."
)
def validate_student_enrollment(
    school_site_id: int = Path(..., description="Identifiant du site d'école", gt=0),
    session_id: Optional[int] = Query(None, description="Identifiant de la session académique (optionnel)", gt=0),
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student)
):
    """
    Valider l'inscription d'un étudiant dans un site d'école.
    
    Cette fonction vérifie si l'étudiant authentifié a une inscription valide
    (acceptée ou inscrite) dans le site d'école spécifié, et retourne les
    informations de review si elles existent.

    Args:
        school_site_id (int): 
            ID du site d'école (>0)
        session_id (Optional[int]): 
            ID de la session académique (>0 si spécifié)
        db (Session): 
            Session de base de données SQLAlchemy
        current_student (Student): 
            Étudiant authentifié
    
    Returns:
        EnrollmentValidationResponse: 
            Objet contenant:
            - has_valid_enrollment (bool): Inscription valide ou non
            - is_reviewed (bool): Review existante ou non
            - review (Optional[ReviewData]): Détails de la review
            - message (str): Message descriptif

    Raises:
        HTTPException:
            - 400: Paramètres invalides
            - 401: Non authentifié
            - 404: Site d'école ou étudiant non trouvé
            - 500: Erreur serveur interne
    """
    try:
        # Utiliser la fonction avec session si spécifiée, sinon la fonction standard
        if session_id is not None:
            is_valid = check_student_enrollment_by_session(
                db=db, 
                student_id=current_student.id, 
                school_site_id=school_site_id,
                session_id=session_id
            )
        else:
            is_valid = check_student_valid_enrollment(
                db=db, 
                student_id=current_student.id, 
                school_site_id=school_site_id
            )
        
        # Initialiser les variables de review
        is_reviewed = False
        review_data = None
        
        # Vérifier la review seulement si l'inscription est valide
        if is_valid:
            review_data = get_student_review_for_school_site(
                db=db,
                student_id=current_student.id,
                school_site_id=school_site_id
            )
            is_reviewed = review_data is not None
        
        message = (
            "Vous avez une inscription valide dans ce site d'école." 
            if is_valid 
            else "Vous n'avez pas d'inscription valide dans ce site d'école."
        )
        
        # Convertir review_data en ReviewData si elle existe
        review_obj = None
        if review_data:
            review_obj = student_enrollment_schemas.ReviewData(**review_data)
        
        return student_enrollment_schemas.EnrollmentValidationResponse(
            student_id=current_student.id,
            school_site_id=school_site_id,
            has_valid_enrollment=is_valid,
            is_reviewed=is_reviewed,
            review=review_obj,
            message=message
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Erreur lors de la validation de l'inscription : {str(e)}"
        )


@router.get(
    "/details/{school_site_id}",
    response_model=student_enrollment_schemas.EnrollmentDetailsResponse,
    summary="Détails d'inscription d'un étudiant",
    description="Fournit des informations détaillées sur l'inscription d'un étudiant dans un site d'école, incluant les informations de review."
)
def get_student_enrollment_details(
    school_site_id: int = Path(..., description="Identifiant du site d'école", gt=0),
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student)
):
    """
    Récupérer les détails d'inscription d'un étudiant dans un site d'école.
    
    Cette fonction retourne des informations complètes sur l'inscription d'un étudiant
    dans un site d'école spécifique, incluant le statut d'inscription et les détails
    de review si disponibles.

    Args:
        school_site_id (int): 
            ID du site d'école (>0)
        db (Session): 
            Session de base de données SQLAlchemy
        current_student (Student): 
            Étudiant authentifié
    
    Returns:
        EnrollmentDetailsResponse: 
            Objet contenant:
            - enrollment_status (str): Statut de l'inscription
            - enrollment_date (Optional[datetime]): Date d'inscription
            - review_status (Optional[str]): Statut de la review
            - review_details (Optional[ReviewDetails]): Détails complets de la review
            - message (str): Message descriptif

    Raises:
        HTTPException:
            - 400: Paramètres invalides
            - 401: Non authentifié
            - 404: Site d'école ou étudiant non trouvé
            - 500: Erreur serveur interne
    """
    try:
        details = check_student_enrollment_with_details(
            db=db, 
            student_id=current_student.id, 
            school_site_id=school_site_id
        )
        
        if "error" in details:
            raise HTTPException(
                status_code=500, 
                detail=f"Erreur lors de la récupération des détails : {details['error']}"
            )
        
        message = (
            f"Détails d'inscription récupérés. Votre statut actuel : {details['enrollment_status']}"
            if details['enrollment_status']
            else "Aucune candidature trouvée pour vous dans ce site d'école."
        )
        
        # Convertir review en ReviewData si elle existe
        review_obj = None
        if details.get('review'):
            review_obj = student_enrollment_schemas.ReviewData(**details['review'])
        
        return student_enrollment_schemas.EnrollmentDetailsResponse(
            student_id=current_student.id,
            school_site_id=school_site_id,
            has_valid_enrollment=details["has_valid_enrollment"],
            enrollment_status=details["enrollment_status"],
            total_applications=details["total_applications"],
            accepted_count=details["accepted_count"],
            enrolled_count=details["enrolled_count"],
            is_reviewed=details.get("is_reviewed", False),
            review=review_obj,
            message=message
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Erreur lors de la récupération des détails : {str(e)}"
        )


@router.get(
    "/my-enrollment/{school_site_id}",
    response_model=student_enrollment_schemas.EnrollmentDetailsResponse,
    summary="Mon inscription dans un site d'école",
    description="Permet à un étudiant de vérifier son propre statut d'inscription dans un site d'école avec les informations de review."
)
def check_my_enrollment(
    school_site_id: int = Path(..., description="Identifiant du site d'école", gt=0),
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student)
):
    """
    Vérifier le statut d'inscription personnel d'un étudiant dans un site d'école.

    Cette fonction permet à un étudiant authentifié de consulter ses propres
    informations d'inscription pour un site d'école spécifique, incluant :
    - Le statut actuel d'inscription
    - Les statistiques de ses candidatures
    - Les détails de sa review si elle existe

    Args:
        school_site_id (int): 
            ID du site d'école (>0)
        db (Session): 
            Session de base de données SQLAlchemy
        current_student (Student): 
            Étudiant authentifié

    Returns:
        EnrollmentDetailsResponse: 
            Objet contenant:
            - has_valid_enrollment (bool): Inscription valide ou non
            - enrollment_status (str): Statut actuel (pending/accepted/enrolled)
            - total_applications (int): Nombre total de candidatures
            - accepted_count (int): Nombre d'acceptations
            - enrolled_count (int): Nombre d'inscriptions validées
            - is_reviewed (bool): Review existante ou non
            - review (Optional[ReviewData]): Détails de la review
            - message (str): Message descriptif

    Raises:
        HTTPException:
            - 400: Paramètres invalides
            - 401: Non authentifié
            - 404: Site d'école non trouvé
            - 500: Erreur serveur interne
    """
    try:
        details = check_student_enrollment_with_details(
            db=db, 
            student_id=current_student.id, 
            school_site_id=school_site_id
        )
        
        if "error" in details:
            raise HTTPException(
                status_code=500, 
                detail=f"Erreur lors de la vérification : {details['error']}"
            )
        
        message = (
            f"Votre statut d'inscription : {details['enrollment_status']}"
            if details['enrollment_status']
            else "Vous n'avez aucune candidature dans ce site d'école."
        )
        
        # Convertir review en ReviewData si elle existe
        review_obj = None
        if details.get('review'):
            review_obj = student_enrollment_schemas.ReviewData(**details['review'])
        
        return student_enrollment_schemas.EnrollmentDetailsResponse(
            student_id=current_student.id,
            school_site_id=school_site_id,
            has_valid_enrollment=details["has_valid_enrollment"],
            enrollment_status=details["enrollment_status"],
            total_applications=details["total_applications"],
            accepted_count=details["accepted_count"],
            enrolled_count=details["enrolled_count"],
            is_reviewed=details.get("is_reviewed", False),
            review=review_obj,
            message=message
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Erreur lors de la vérification : {str(e)}"
        )


@router.get(
    "/my-review/{school_site_id}",
    response_model=student_enrollment_schemas.ReviewData,
    summary="Ma review pour un site d'école",
    description="Récupère la review donnée par l'étudiant pour un site d'école spécifique."
)
def get_my_review(
    school_site_id: int = Path(..., description="Identifiant du site d'école", gt=0),
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student)
):
    """
    Récupérer la review d'un étudiant pour un site d'école.

    Cette fonction retourne les détails complets de la review laissée par un étudiant
    sur un site d'école spécifique, si elle existe.
    
    Args:
        school_site_id (int): 
            ID du site d'école (>0)
        db (Session): 
            Session de base de données SQLAlchemy
        current_student (Student): 
            Étudiant authentifié

    Returns:
        ReviewData: 
            Objet contenant:
            - rating (int): Note attribuée (1-5)
            - comment (Optional[str]): Commentaire
            - created_at (datetime): Date de création
            - updated_at (Optional[datetime]): Date de mise à jour

    Raises:
        HTTPException:
            - 400: Paramètres invalides
            - 401: Non authentifié
            - 404: Review non trouvée
            - 500: Erreur serveur interne
    """
    try:
        # Vérifier d'abord si l'étudiant a une inscription valide
        is_valid = check_student_valid_enrollment(
            db=db, 
            student_id=current_student.id, 
            school_site_id=school_site_id
        )
        
        if not is_valid:
            raise HTTPException(
                status_code=403, 
                detail="Vous devez avoir une inscription valide pour consulter votre review."
            )
        
        # Récupérer la review
        review_data = get_student_review_for_school_site(
            db=db,
            student_id=current_student.id,
            school_site_id=school_site_id
        )
        
        if not review_data:
            raise HTTPException(
                status_code=404, 
                detail="Aucune review trouvée pour ce site d'école."
            )
        
        return student_enrollment_schemas.ReviewData(**review_data)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Erreur lors de la récupération de la review : {str(e)}"
        )
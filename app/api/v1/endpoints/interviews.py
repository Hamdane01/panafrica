from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.decorators.v1.disable_route import disable_route
from app.schemas.v1 import interview as interview_schemas
from app.models.v1.interview import InterviewStatus
from app.schemas.v1 import student as student_schemas
from app.schemas.v1 import user as user_schemas
from app.services.v1 import interview_service
from app.utils.database import get_db
from app.utils.auth import get_current_student, get_current_user
from typing import Optional

router = APIRouter(prefix="/interviews")


@router.post("/create", response_model=interview_schemas.Interview)
@disable_route()
def create_interview(interview_request :interview_schemas.InterviewInput,
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student),
):
    """
    Crée un nouvel entretien pour un étudiant.
    
    Cette fonction permet à un étudiant authentifié de programmer un entretien.
    L'entretien est enregistré en base de données avec les informations fournies.
    
    Args:
        interview_request (InterviewInput): Données de l'entretien à créer.
            - Contient les détails comme la date, l'heure et le type d'entretien.
        db (Session): Session de base de données SQLAlchemy.
        current_student (Student): Étudiant actuellement authentifié.
    
    Returns:
        Interview: Objet représentant l'entretien créé avec tous ses détails.
    
    Raises:
        HTTPException:
            - 400 en cas d'erreur de validation des données
            - 401 si l'étudiant n'est pas authentifié
            - 404 si l'étudiant n'existe pas
    """
    try:

        interview = interview_service.create_interview(
            db=db, student_id=current_student.id,interview_request=interview_request
        )
        return interview

    except HTTPException as e:
        raise e

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=list[interview_schemas.Interview])
@disable_route()
def read_interviews(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
):
    """
    Récupère la liste de tous les entretiens avec pagination optionnelle.
    
    Cette fonction retourne tous les entretiens enregistrés dans le système,
    avec possibilité de pagination via les paramètres skip et limit.
    
    Args:
        skip (int): Nombre d'enregistrements à sauter (pour la pagination).
        limit (int): Nombre maximum d'enregistrements à retourner.
        db (Session): Session de base de données SQLAlchemy.
    
    Returns:
        List[Interview]: Liste des entretiens avec leurs détails complets.
    
    Raises:
        HTTPException:
            - 400 en cas d'erreur lors de la récupération des données
    """

    try:

        interview = interview_service.get_interviews(db=db, skip=skip, limit=limit)
        return interview

    except HTTPException as e:
        raise e

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/student", response_model=interview_schemas.Interview)
@disable_route()
def read_student_interview(
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student),
):
    """
    Récupère l'entretien d'un étudiant spécifique.
    
    Cette fonction retourne les détails de l'entretien associé à l'étudiant
    actuellement authentifié.
    
    Args:
        db (Session): Session de base de données SQLAlchemy.
        current_student (Student): Étudiant actuellement authentifié.
    
    Returns:
        Interview: Détails complets de l'entretien de l'étudiant.
    
    Raises:
        HTTPException:
            - 404 si aucun entretien n'est trouvé pour cet étudiant
            - 400 en cas d'erreur lors de la récupération
            - 401 si l'étudiant n'est pas authentifié
    """

    try:

        interview = interview_service.get_interview_by_student(
            db=db, student_id=current_student.id
        )
        if not interview:
            raise HTTPException(status_code=404, detail="Interview not found")
        
        return interview

    except HTTPException as e:
        raise e

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{interview_id}", response_model=interview_schemas.Interview)
@disable_route()
def read_interview( interview_id: int,db: Session = Depends(get_db)
):
    """
    Récupère un entretien spécifique par son ID.
    
    Cette fonction permet d'obtenir les détails complets d'un entretien
    en utilisant son identifiant unique.
    
    Args:
        interview_id (int): Identifiant unique de l'entretien à récupérer.
        db (Session): Session de base de données SQLAlchemy.
    
    Returns:
        Interview: Détails complets de l'entretien demandé.
    
    Raises:
        HTTPException:
            - 404 si l'entretien n'est pas trouvé
            - 400 en cas d'erreur lors de la récupération
    """

    try:

        interview = interview_service.get_interview(db=db,interview_id=interview_id)
        return interview

    except HTTPException as e:
        raise e

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/schedule/{interview_id}", response_model=interview_schemas.Interview)
@disable_route()
def schedule_interview( interview_id: int,interview_request :interview_schemas.InterviewInput, db: Session = Depends(get_db),
                        current_user: user_schemas.User = Depends(get_current_user)):
    """
    Programme un entretien en mettant à jour son horaire et son statut.
    
    Cette fonction permet à un administrateur de fixer la date et l'heure d'un entretien
    et de mettre à jour son statut (par exemple de 'pending' à 'scheduled').
    
    Args:
        interview_id (int): Identifiant unique de l'entretien à programmer.
        interview_request (InterviewInput): Contient les nouvelles informations de planification :
            - scheduled_time: Nouvelle date/heure de l'entretien
            - status: Nouveau statut (optionnel)
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Administrateur actuellement authentifié.
    
    Returns:
        Interview: L'entretien mis à jour avec les nouvelles informations.
    
    Raises:
        HTTPException:
            - 404 si l'entretien n'est pas trouvé
            - 400 en cas d'erreur de validation des données
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
    """
    try:

        # Retrieve the interview
        interview = interview_service.get_interview(db=db, interview_id=interview_id)
        if not interview:
            raise HTTPException(status_code=404, detail="Interview not found")

        # Update the scheduled time and status
        updated_interview = interview_service.update_interview(
            db=db, interview_id=interview_id, interview_request=interview_request,current_user=current_user
        )
        return updated_interview

    except HTTPException as e:
        raise e

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/complete/{interview_id}", response_model=interview_schemas.Interview)
@disable_route()
def complete_interview(
    interview_id: int,
    db: Session = Depends(get_db),
):
    """
    Marque un entretien comme terminé.
    
    Cette fonction permet de mettre à jour le statut d'un entretien
    pour indiquer qu'il a été réalisé (statut 'completed').
    
    Args:
        interview_id (int): Identifiant unique de l'entretien à marquer comme terminé.
        db (Session): Session de base de données SQLAlchemy.
    
    Returns:
        Interview: L'entretien mis à jour avec le nouveau statut.
    
    Raises:
        HTTPException:
            - 404 si l'entretien n'est pas trouvé
            - 400 en cas d'erreur lors de la mise à jour
    """
    try:
        # Retrieve the interview
        interview = interview_service.get_interview(db=db, interview_id=interview_id)
        if not interview:
            raise HTTPException(status_code=404, detail="Interview not found")

        # Update the status to 'completed'
        updated_interview = interview_service.mark_as_completed(
            db=db, interview_id=interview_id
        )
        return updated_interview

    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    
@router.delete("/{interview_id}", response_model=dict)
@disable_route()
def delete_pending_interview(
    interview_id: int,
    db: Session = Depends(get_db),
):
    """
    Supprime un entretien uniquement si son statut est 'pending'.
    
    Cette fonction permet de supprimer un entretien du système,
    mais seulement s'il n'a pas encore été programmé (statut 'pending').
    
    Args:
        interview_id (int): Identifiant unique de l'entretien à supprimer.
        db (Session): Session de base de données SQLAlchemy.
    
    Returns:
        dict: Message de confirmation de la suppression.
            - message: "Interview deleted successfully"
    
    Raises:
        HTTPException:
            - 404 si l'entretien n'est pas trouvé
            - 400 si l'entretien n'est pas dans l'état 'pending'
            - 400 en cas d'erreur lors de la suppression
    """
    try:
        # Retrieve the interview
        interview = interview_service.get_interview(db=db, interview_id=interview_id)
        if not interview:
            raise HTTPException(status_code=404, detail="Interview not found")

        # Check if the status is 'pending'
        if interview.status != InterviewStatus.pending:
            raise HTTPException(
                status_code=400,
                detail="Only interviews with status 'Pending' can be deleted",
            )

        # Delete the interview
        interview_service.delete_interview(db=db, interview_id=interview_id)

        return {"message": "Interview deleted successfully"}

    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

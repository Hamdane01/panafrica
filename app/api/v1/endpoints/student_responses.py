from fastapi import APIRouter, Depends, HTTPException, UploadFile,Form , File
from sqlalchemy.orm import Session
from app.utils.database import get_db
from app.schemas.v1 import student_response as student_response_schemas, information_request as information_request_schemas, student as student_schemas
from app.services.v1 import student_response_service
from app.utils.auth import get_current_student
from typing import Optional

# Creating an APIRouter instance with a prefix for all routes
router = APIRouter(prefix="/student_responses")

@router.post("/", response_model=list[information_request_schemas.InformationRequest], summary="Submit a response to an information request")
def submit_student_response(
    information_request_id: int = Form(..., gt=0, description="The information request ID must be a positive integer."),
    response_text: Optional[str] = Form(None, min_length=5, max_length=1000, description="The response text must be between 5 and 1000 characters."),
    file: Optional[UploadFile] = File(None, description="A file can be uploaded if the request type requires a document."),
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student),
):
    """
    Soumettre une réponse à une demande d'information.

    Cet endpoint permet à un étudiant de répondre à une demande d'information,
    soit par du texte, soit par un fichier selon le type de demande.

    Args:
        information_request_id (int): 
            ID de la demande d'information (>0)
        response_text (Optional[str]): 
            Texte de réponse (5-1000 caractères)
            Requis si la demande ne nécessite pas de fichier
        file (Optional[UploadFile]): 
            Fichier à uploader si la demande nécessite un document
        db (Session): 
            Session de base de données
        current_student (Student): 
            Étudiant authentifié

    Returns:
        List[InformationRequest]: 
            Liste des demandes d'information mises à jour avec:
            - id (int): ID de la demande
            - request_text (str): Texte de la demande
            - response_status (str): Statut de la réponse
            - response_date (Optional[datetime]): Date de réponse
            - response_text (Optional[str]): Texte de réponse
            - response_file_url (Optional[str]): URL du fichier

    Raises:
        HTTPException:
            - 400: Paramètres invalides ou réponse inappropriée
            - 401: Non authentifié
            - 404: Demande non trouvée
            - 422: Erreur de validation
            - 500: Erreur serveur interne
    """
    try:        
        return student_response_service.submit_student_response(
            db=db, 
            information_request_id=information_request_id, 
            response_text=response_text, 
            file=file, 
            current_student=current_student
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
@router.get("/get-by-information-request/{information_request_id}", response_model=list[student_response_schemas.StudentResponse])
def get_student_responses_by_information_request(
    information_request_id: int, 
    db: Session = Depends(get_db)
):
    """
    Récupérer les réponses étudiantes liées à une demande d'information.

    Cet endpoint retourne toutes les réponses associées à une demande d'information
    spécifique, identifiée par son ID.
    
    Args:
        information_request_id (int): 
            ID de la demande d'information (>0)
        db (Session): 
            Session de base de données
    
    Returns:
        List[StudentResponse]: 
            Liste des réponses contenant pour chacune:
            - id (int): ID de la réponse
            - information_request_id (int): ID de la demande
            - student_id (int): ID de l'étudiant
            - response_text (Optional[str]): Texte de réponse
            - file_url (Optional[str]): URL du fichier
            - created_at (datetime): Date de création
            - student (Student): Informations de l'étudiant

    Raises:
        HTTPException:
            - 404: Aucune réponse trouvée
            - 500: Erreur serveur interne
    """
    try:        
        return student_response_service.get_student_responses_by_information_request(
            db=db, information_request_id=information_request_id
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
@router.get("/{student_response_id}", response_model=student_response_schemas.StudentResponse)
def get_student_response(student_response_id: int, db: Session = Depends(get_db)):
    """
    Récupérer une réponse étudiante spécifique par son ID.

    Cet endpoint retourne les détails complets d'une réponse étudiante
    en utilisant son identifiant unique.
    
    Args:
        student_response_id (int): 
            ID de la réponse étudiante (>0)
        db (Session): 
            Session de base de données
    
    Returns:
        StudentResponse: 
            Objet contenant:
            - id (int): ID de la réponse
            - information_request_id (int): ID de la demande liée
            - student_id (int): ID de l'étudiant
            - response_text (Optional[str]): Texte de réponse
            - file_url (Optional[str]): URL du fichier
            - created_at (datetime): Date de création
            - student (Student): Informations de l'étudiant
            - information_request (InformationRequest): Détails de la demande

    Raises:
        HTTPException:
            - 404: Réponse non trouvée
            - 500: Erreur serveur interne
    """
    try:        
        return student_response_service.get_student_response(
            db=db, student_response_id=student_response_id
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
@router.put("/{student_response_id}", response_model=student_response_schemas.StudentResponse)
def update_student_response(
    student_response_id: int, 
    response_data: student_response_schemas.StudentResponseInput, 
    db: Session = Depends(get_db)
):
    """
    Mettre à jour une réponse étudiante existante.

    Cet endpoint permet de modifier le contenu d'une réponse déjà soumise,
    soit le texte, soit le fichier joint.
    
    Args:
        student_response_id (int): 
            ID de la réponse à modifier (>0)
        response_data (StudentResponseInput): 
            Objet contenant:
            - response_text (Optional[str]): Nouveau texte de réponse
            - file (Optional[UploadFile]): Nouveau fichier à uploader
        db (Session): 
            Session de base de données
    
    Returns:
        StudentResponse: 
            Réponse mise à jour avec:
            - Nouveau contenu (texte ou fichier)
            - updated_at (datetime): Date de modification
            - Autres détails inchangés

    Raises:
        HTTPException:
            - 400: Paramètres invalides
            - 403: Non autorisé (si tentative de modification par un autre étudiant)
            - 404: Réponse non trouvée
            - 422: Erreur de validation
            - 500: Erreur serveur interne
    """
    try:        
        return student_response_service.update_student_response(
            db=db, student_response_id=student_response_id, response_data=response_data
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

  
@router.delete("/{student_response_id}", response_model=list[information_request_schemas.InformationRequest])
def delete_student_response(student_response_id: int, db: Session = Depends(get_db)):
    """
    Supprimer une réponse étudiante par son ID.

    Cet endpoint permet de supprimer définitivement une réponse étudiante
    et met à jour le statut de la demande d'information associée.

    Args:
        student_response_id (int): 
            ID de la réponse à supprimer (>0)
        db (Session): 
            Session de base de données

    Returns:
        List[InformationRequest]: 
            Liste des demandes d'information mises à jour avec:
            - response_status: passé à "pending"
            - response_text: nullé
            - response_file_url: nullé

    Raises:
        HTTPException:
            - 404: Réponse non trouvée
            - 500: Erreur serveur interne
    """
    try:        
        return student_response_service.delete_student_response(
            db=db, student_response_id=student_response_id
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
@router.get(
    "/download/{student_response_id}",
    response_model=student_response_schemas.StudentResponse,
)
def download_student_response(
    student_response_id: int, db: Session = Depends(get_db)
):
    """
    Télécharger le contenu d'une réponse étudiante.

    Cet endpoint permet de récupérer le contenu complet d'une réponse étudiante,
    y compris le fichier joint si disponible.

    Args:
        student_response_id (int): 
            ID de la réponse à télécharger (>0)
        db (Session): 
            Session de base de données

    Returns:
        StudentResponse: 
            Objet contenant:
            - id (int): ID de la réponse
            - response_text (Optional[str]): Texte de réponse
            - file_url (Optional[str]): URL de téléchargement du fichier
            - file_content (Optional[bytes]): Contenu du fichier (si applicable)
            - information_request (InformationRequest): Détails de la demande liée

    Raises:
        HTTPException:
            - 404: Réponse non trouvée
            - 410: Fichier non disponible
            - 500: Erreur serveur interne
    """
    db_student_response = (
        student_response_service.download_student_response(
            db, student_response_id=student_response_id
        )
    )
    return db_student_response
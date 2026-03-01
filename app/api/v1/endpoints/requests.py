from fastapi import APIRouter, Depends, HTTPException, Request, Query, File, UploadFile, Form
from sqlalchemy.orm import Session
from typing import Optional, List

from app.decorators.v1.permissions import require_permissions
from app.services.v1 import request_service, student_filiere_service
from app.utils.database import get_db
from app.schemas.v1 import (
    request as request_schemas,
    user as user_schemas,
    student as student_schemas,
    student_filiere as student_filiere_schemas,
    school_site as school_site_schemas,
    filiere_school_site_session as filiere_school_site_session_schemas
)
from app.services.v1.permission_service import PermissionService  # if needed
from app.services.v1 import request_service, student_filiere_service, school_site_service,filiere_school_site_session_service
from app.utils.auth import get_current_user, get_current_student
from app.models.v1.request import *
from app.models.v1.student_filiere import ApplicationStatus
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/requests")


@router.post("/", response_model=request_schemas.Request)
@require_permissions([PermissionEnum.CREATE_REQUEST, PermissionEnum.CREATE_REQUEST_SA], _or=True)
def create_request(
    request: request_schemas.RequestInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Créer une nouvelle demande (request) dans le système.

    Cette fonction permet à un utilisateur authentifié avec les permissions appropriées de créer
    une nouvelle demande dans le système. Les demandes peuvent concerner différents types d'entités
    (inscriptions, sites scolaires, filières, etc.) selon le contexte métier.

    :param request: Données de la demande à créer
    :type request: RequestInput
    :param db: Session SQLAlchemy pour l'accès à la base de données
    :type db: Session
    :param current_user: Utilisateur authentifié effectuant la demande
    :type current_user: User

    :return: L'objet Request créé avec tous ses détails
    :rtype: Request

    :raises HTTPException:
        - 400 si les données sont invalides
        - 401 si l'utilisateur n'est pas authentifié
        - 403 si l'utilisateur n'a pas les permissions nécessaires
        - 500 en cas d'erreur serveur
    """
    try:
        return request_service.create_request(db=db, request=request, current_user=current_user)
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/student", response_model=request_schemas.Request)
def create_request_by_student(
    request: request_schemas.RequestInput,
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student),
):
    """
    Créer une nouvelle demande en tant qu'étudiant.

    Cette fonction permet à un étudiant authentifié de créer une demande dans le système.
    Typiquement utilisé pour les demandes liées aux inscriptions ou aux dossiers étudiants.

    Args:
        request (RequestInput): 
            - Données de la demande à créer
            - Contient les mêmes champs que pour create_request
        db (Session): Session SQLAlchemy pour l'accès à la base de données
        current_student (Student): Étudiant authentifié effectuant la demande

    Returns:
        Request: L'objet Request créé avec tous ses détails

    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 401 si l'étudiant n'est pas authentifié
            - 500 en cas d'erreur serveur
    """
    try:
        return request_service.create_request_by_student(db=db, request=request, current_student=current_student)
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/upload_file", response_model=request_schemas.Request)
@require_permissions([PermissionEnum.UPLOAD_FILE])
def upload_file(
    entity_type: EntityType = Form(...),
    entity_id: int = Form(...),
    data: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Téléverser un fichier associé à une entité spécifique.

    Cette fonction permet de téléverser un fichier (document, image, etc.) et de l'associer
    à une entité existante dans le système (demande, inscription, etc.). Requiert la permission
    UPLOAD_FILE.

    Paramètres :
        entity_type (EntityType) : Type de l'entité à laquelle associer le fichier
        entity_id (int) : ID de l'entité cible
        data (str) : Métadonnées supplémentaires au format JSON stringifié
        file (UploadFile) : Fichier à téléverser (PDF, image, etc.)
        db (Session) : Session SQLAlchemy pour l'accès à la base de données
        current_user (User) : Utilisateur authentifié effectuant le téléversement

    Renvoie :
        Request : La demande mise à jour avec les informations du fichier

    Lève :
        HTTPException :
            - 400 si le fichier est invalide ou le téléversement échoue
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas la permission UPLOAD_FILE
            - 500 en cas d'erreur serveur
    """
    try:
        return request_service.upload_file(
            db=db,
            entity_type=entity_type,
            entity_id=entity_id,
            data=data,
            file=file,
            current_user=current_user,
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/filter", response_model=List[request_schemas.Request])
@require_permissions([PermissionEnum.READ_REQUEST, PermissionEnum.READ_REQUEST_SA], _or=True)
def read_requests(
    searchRequest: request_schemas.SearchRequestsInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupérer des demandes selon des critères de filtrage.

    Cette fonction permet de rechercher des demandes selon divers critères (type, statut, date, etc.).
    Requiert soit READ_REQUEST soit READ_REQUEST_SA permission.

    Paramètres :
        searchRequest (SearchRequestsInput) : Critères de recherche (filtres, pagination, tri)
        db (Session) : Session SQLAlchemy pour l'accès à la base de données
        current_user (User) : Utilisateur authentifié effectuant la recherche

    Renvoie :
        List[Request] : Liste des demandes correspondant aux critères

    Lève :
        HTTPException :
            - 400 si les critères sont invalides
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 500 en cas d'erreur serveur
    """
    try:
        return request_service.get_requests(db=db, searchRequest=searchRequest, current_user=current_user)
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/student/filter", response_model=List[request_schemas.Request])
def read_student_requests(
    searchRequest: request_schemas.SearchRequestsInput,
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student),
):
    """
    Récupérer les demandes d'un étudiant selon des critères de filtrage.

    Version spécifique pour les étudiants, permettant de récupérer uniquement les demandes
    qui leur sont associées, sans besoin de permissions spécifiques.

    :param searchRequest: Critères de recherche (même format que read_requests)
    :type searchRequest: SearchRequestsInput
    :param db: Session SQLAlchemy pour l'accès à la base de données
    :type db: Session
    :param current_student: Étudiant authentifié effectuant la recherche
    :type current_student: Student

    :return: Liste des demandes de l'étudiant correspondant aux critères
    :rtype: List[Request]

    :raises HTTPException:
        - 400 si les critères sont invalides
        - 401 si l'étudiant n'est pas authentifié
        - 500 en cas d'erreur serveur
    """
    try:
        return request_service.get_student_requests(db=db, searchRequest=searchRequest, current_student=current_student)
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{request_id}")
def delete_request(
    request_id: int,
    db: Session = Depends(get_db)
):
    """
    Supprimer une demande par son ID.

    Cette fonction permet de supprimer définitivement une demande du système.
    Attention : cette action est irréversible.

    Args:
        request_id (int): ID de la demande à supprimer
        db (Session): Session SQLAlchemy pour l'accès à la base de données

    Returns:
        dict: Message de confirmation de suppression

    Raises:
        HTTPException:
            - 404 si la demande n'existe pas
            - 400 en cas d'erreur pendant la suppression
            - 500 en cas d'erreur serveur
    """
    try:
        return request_service.delete_request(db=db, request_id=request_id)
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/validate/{request_id}",response_model=request_schemas.Request)
@require_permissions([PermissionEnum.VALIDATE_REQUEST])
def validate_request(
    request_id: int,
    validRequestInput: request_schemas.ValidRequestInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Valider ou rejeter une demande.

    Cette fonction permet à un utilisateur avec la permission VALIDATE_REQUEST de changer
    le statut d'une demande (APPROVED, REJECTED, etc.) et déclenche les actions métier
    associées selon le type de demande et d'entité concernée.

    :param request_id: ID de la demande à valider
    :type request_id: int
    :param validRequestInput: Contient le nouveau statut et un commentaire optionnel
    :type validRequestInput: ValidRequestInput
    :param db: Session SQLAlchemy pour l'accès à la base de données
    :type db: Session
    :param current_user: Utilisateur authentifié validant la demande
    :type current_user: User

    :return: La demande mise à jour avec son nouveau statut
    :rtype: Request

    :raises HTTPException:
        - 404 si la demande n'existe pas
        - 400 si la validation échoue
        - 401 si l'utilisateur n'est pas authentifié
        - 403 si l'utilisateur n'a pas la permission VALIDATE_REQUEST
        - 500 en cas d'erreur serveur

    :Notes:
        - Selon le type de demande et d'entité, peut déclencher des actions métier complexes
        (création/mise à jour/suppression d'inscriptions, sites scolaires, filières, etc.)
    """
    
    try:
        request = request_service.get_request(db=db, request_id=request_id)
        if not request:
            raise HTTPException(status_code=404, detail="Request not found")

        if request.status == RequestStatus.APPROVED:
            raise HTTPException(status_code=404, detail="Request aleardry approved")

        if validRequestInput.status == RequestStatus.APPROVED:
            if request.entity_type == EntityType.REGISTRATION_REQUEST:
                if request.request_type == RequestType.DELETE:
                    student_filiere_service.delete_student_filiere(
                        db=db, student_filiere_id=request.entity_id
                    )
                if request.request_type == RequestType.CANCEL_FINAL_CHOICE:
                    student_filiere_service.cancel_student_final_choice(
                        db=db, student_filiere_id=request.entity_id
                    )
                if request.request_type == RequestType.REJECT:
                    student_filiere_data = (
                        student_filiere_schemas.StudentFiliereStatusInput(
                            **request.data
                        )
                    )
                    student_filiere_data.status=ApplicationStatus.rejected
                    student_filiere_service.change_student_filiere_status(
                        db=db,
                        student_filiere_id=request.entity_id,
                        student_filiere=student_filiere_data,
                    )
                if request.request_type == RequestType.REJECTED_REGISTRATION:
                    student_filiere_data = (
                        student_filiere_schemas.StudentFiliereStatusInput(**request.data)
                    )
                    student_filiere_data.status=ApplicationStatus.rejected_registration
                    student_filiere_service.reject_student_registration_approved(
                        db=db, student_filiere_id=request.entity_id,
                        student_filiere=student_filiere_data
                    )
                    
            if request.entity_type == EntityType.SCHOOL_SITE:
                if request.request_type == RequestType.ADD:
                    school_site_data = (
                        school_site_schemas.SchoolSiteInput(**request.data)
                    )
                    school_site_service.create_school_site(
                        db=db, school_site=school_site_data, current_user=current_user
                    )
                if request.request_type == RequestType.UPDATE:
                    school_site_data = (
                        school_site_schemas.SchoolSiteInput(**request.data)
                    )
                    school_site = school_site_service.get_school_site(db, school_site_id=request.entity_id)
                    if(school_site.signature != request.data["signature"]):
                        
                        school_site_service.update_signature(
                            db=db, school_site_id=request.entity_id,  signature= request.data["signature"]
                        )
                    else:
                        school_site_service.update_school_site(
                            db=db, school_site_id=request.entity_id,  school_site=school_site_data, current_user=current_user
                        )
                    
                if request.request_type == RequestType.DELETE:
                    school_site_service.delete_school_site(
                        db=db, school_site_id=request.entity_id
                    )
                    
                if request.request_type == RequestType.DISABLE:
                    school_site_service.activate_school_site(
                        db=db, school_site_id=request.entity_id
                    )
                    
            if request.entity_type == EntityType.FILIERE:                
                if request.request_type == RequestType.UPDATE:
                    filiere_school_site_data = (
                        filiere_school_site_session_schemas.FiliereSchoolSiteSessionUpdate(**request.data)
                    )
                    
                    filiere_school_site_session_service.update_filiere_school_site(
                        db=db,  filiere_school_site_session=filiere_school_site_data, current_user=current_user
                    )
                    
                if request.request_type == RequestType.DELETE:
                    filiere_school_site_session_service.delete_filiere_school_site_session(
                        db=db, filiere_school_site_session_id=request.entity_id
                    )
                    
                if request.request_type == RequestType.ACTIVE:
                    filiere_school_site_session_service.activate_filiere_school_site_session(
                        db=db, filiere_school_site_session_id=request.entity_id
                    )
                    
                if request.request_type == RequestType.DISABLE:
                    filiere_school_site_session_service.disactivate_filiere_school_site_session(
                        db=db, filiere_school_site_session_id=request.entity_id
                    )
                    
        
                  
        db_request = request_service.change_request_status(db=db, request_id=request_id, validRequestInput=validRequestInput,current_user=current_user)
       
        return db_request
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
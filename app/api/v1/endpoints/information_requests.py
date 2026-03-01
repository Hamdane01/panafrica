from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.utils.database import get_db

from app.decorators.v1.permissions import require_permissions
from app.schemas.v1 import information_request as information_request_schemas
from app.schemas.v1 import user as user_schemas
from app.models.v1.information_request import InformationRequestStatus
from app.services.v1 import information_request_service
from typing import Optional
from app.utils.enums.permissions_enum import PermissionEnum
from app.utils.auth import get_current_user


# Creating an APIRouter instance with a prefix for all routes
router = APIRouter(prefix="/information_requests")

@router.post("/", response_model=information_request_schemas.InformationRequest)
@require_permissions([PermissionEnum.CREATE_INFORMATION_REQUEST_SA])
def create_information_request(
    request_data: information_request_schemas.InformationRequestInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Crée une nouvelle demande d'information.
    
    Permet aux administrateurs d'enregistrer des demandes d'information
    pour les étudiants. Nécessite CREATE_INFORMATION_REQUEST_SA.
    
    Args:
        request_data (InformationRequestInput): Données contenant :
            - student_filiere_id (int): ID de la filière étudiante
            - request_type (str): Type de demande
            - content (str): Contenu détaillé
            - status (InformationRequestStatus): Statut initial
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        InformationRequest: La demande créée avec son ID.
    
    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Filière étudiante introuvable
    """
    try:
        return information_request_service.create_information_request(db=db, request_data=request_data)
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{student_filiere_id}", response_model=list[information_request_schemas.InformationRequest])
def get_information_requests(
    student_filiere_id: int, search:str,
    status:Optional[InformationRequestStatus]=None, db: Session = Depends(get_db),
):
    """
    Récupère les demandes d'information pour une filière étudiante.
    
    Liste toutes les demandes liées à une filière étudiante spécifique
    avec possibilité de filtrage par statut et recherche textuelle.
    
    Args:
        student_filiere_id (int): ID de la filière étudiante.
        search (str): Terme de recherche dans le contenu.
        status (InformationRequestStatus, optional): Statut à filtrer.
        db (Session): Session SQLAlchemy.
    
    Returns:
        List[InformationRequest]: Liste des demandes correspondantes.
    
    Raises:
        HTTPException:
            - 400: Paramètres invalides
            - 404: Aucune demande trouvée
    """
    try:
        return information_request_service.get_information_requests(db=db, student_filiere_id=student_filiere_id,search=search,status=status)
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/get-by-id/{information_request_id}", response_model=information_request_schemas.InformationRequest)
@require_permissions([PermissionEnum.READ_INFORMATION_REQUEST_SA])
def read_information_request(
    information_request_id: int, 
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupère une demande d'information spécifique par son ID.
    
    Donne accès aux détails complets d'une demande.
    Nécessite READ_INFORMATION_REQUEST_SA.
    
    Args:
        information_request_id (int): ID unique de la demande.
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        InformationRequest: La demande avec tous ses détails.
    
    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Demande introuvable
    """
    try:
        return information_request_service.get_information_request(db=db, information_request_id=information_request_id)
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@router.put("/{information_request_id}", response_model=information_request_schemas.InformationRequest)
@require_permissions([PermissionEnum.UPDATE_INFORMATION_REQUEST_SA])
def update_information_request(
    information_request_id: int,
    request_data: information_request_schemas.InformationRequestInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Met à jour une demande d'information existante.
    
    Permet de modifier le statut ou le contenu d'une demande.
    Nécessite UPDATE_INFORMATION_REQUEST_SA.
    
    Args:
        information_request_id (int): ID de la demande à modifier.
        request_data (InformationRequestInput): Nouvelles données contenant :
            - status (InformationRequestStatus): Nouveau statut
            - response (str, optional): Réponse administrative
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        InformationRequest: La demande mise à jour.
    
    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Demande introuvable
    """
    try:
        return information_request_service.update_information_request(db=db, information_request_id=information_request_id, request_data=request_data)
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@router.patch("/update-status/{information_request_id}", response_model=information_request_schemas.InformationRequest)
@require_permissions([PermissionEnum.UPDATE_INFORMATION_REQUEST_STATUS_SA])
def update_information_request_status(
    information_request_id: int,
    data: information_request_schemas.InformationRequestStatusUpdate,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Met à jour le statut d'une demande d'information.
    
    Permet de faire évoluer le workflow d'une demande (en cours, traité, etc.).
    Nécessite UPDATE_INFORMATION_REQUEST_STATUS_SA.
    
    Args:
        information_request_id (int): ID de la demande à modifier.
        data (InformationRequestStatusUpdate): Données contenant :
            - new_status (InformationRequestStatus): Nouveau statut
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        InformationRequest: La demande avec son nouveau statut.
    
    Raises:
        HTTPException:
            - 400: Statut invalide
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Demande introuvable
            - 409: Transition de statut non autorisée
    """
    try:
        return information_request_service.update_information_request_status(db=db, information_request_id=information_request_id, new_status=data.new_status)
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{information_request_id}")
@require_permissions([PermissionEnum.DELETE_INFORMATION_REQUEST_SA])
def delete_information_request(
    information_request_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Supprime définitivement une demande d'information.
    
    Cette action est irréversible. Nécessite DELETE_INFORMATION_REQUEST_SA.
    
    Args:
        information_request_id (int): ID de la demande à supprimer.
        db (Session): Session SQLAlchemy.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        dict: Confirmation avec status_code 204.
    
    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Demande introuvable
    """
    try:
        return information_request_service.delete_information_request(db=db, information_request_id=information_request_id)
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

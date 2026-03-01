from fastapi import APIRouter, Depends, HTTPException, Query, Request, status, Path, Body
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import Optional, Dict, Any, List
import logging

from app.decorators.v1.permissions import require_permissions
from app.schemas.v1.school_admin_registration import (
    SchoolAdminRegistrationRequestCreate,
    SchoolAdminRegistrationRequestUpdate,
    SchoolAdminRegistrationRequestOut,
    SchoolAdminRegistrationRequestList
)
from app.schemas.v1 import user as user_schemas
from app.models.v1.school_admin_registration import StatusRequest
from app.services.v1 import school_admin_registration_service
from app.utils.database import get_db
from app.schemas.v1.user import User
from app.utils.auth import get_current_user
from app.utils.config import settings
from app.utils.enums.permissions_enum import PermissionEnum
#admin
# Logger setup
logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/school-admin-registration-requests",
    tags=["School Admin Registration"],
    responses={
        status.HTTP_400_BAD_REQUEST: {"description": "Invalid data"},
        status.HTTP_401_UNAUTHORIZED: {"description": "Not authenticated"},
        status.HTTP_403_FORBIDDEN: {"description": "Action not authorized"},
        status.HTTP_404_NOT_FOUND: {"description": "Resource not found"},
        status.HTTP_409_CONFLICT: {"description": "Data conflict"},
        status.HTTP_500_INTERNAL_SERVER_ERROR: {"description": "Server error"}
    }
)
#open
@router.post(
    "/register", 
    response_model=SchoolAdminRegistrationRequestOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create a registration request",
    response_description="Request created successfully"
)
def create_request(
    request_data: SchoolAdminRegistrationRequestCreate = Body(..., description="Request data"),
    db: Session = Depends(get_db),
    request: Request = None
):
    """
    Créer une nouvelle demande d'enregistrement d'administrateur scolaire.

    Ce endpoint permet à un utilisateur de soumettre une demande pour devenir administrateur
    d'une école. La demande est créée avec le statut 'new' et l'IP du client est enregistrée
    si la configuration le permet.

    Args:
        request_data (SchoolAdminRegistrationRequestCreate): 
            Données de la demande contenant :
            - school_id (int): ID de l'école concernée
            - user_email (str): Email de l'administrateur
            - user_first_name (str): Prénom de l'administrateur
            - user_last_name (str): Nom de famille de l'administrateur
            - phone_number (str): Numéro de téléphone
            - job_title (str): Poste occupé
        db (Session): Session de base de données SQLAlchemy.
        request (Request): Objet Request FastAPI pour récupérer l'IP client.

    Returns:
        SchoolAdminRegistrationRequestOut: Détails de la demande créée.

    Raises:
        HTTPException:
            - 400 si l'IP client ne peut être récupérée
            - 409 si une demande existe déjà pour cette école/email
            - 500 en cas d'erreur serveur
    """
    request_data_dict = request_data.dict()
    request_data_dict["status"] = StatusRequest.new
    
    if request and settings.CAPTURE_REQUEST_IP:
        client_ip = request.client.host
        if not client_ip:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unable to retrieve the client's IP address"
            )
        request_data_dict["ip_request"] = client_ip
        request_data_dict["user_id"] = None
        request_data = SchoolAdminRegistrationRequestCreate(**request_data_dict)
    
    return school_admin_registration_service.SchoolAdminRegistrationRequestService.create(
        db, request_data
    )

@router.get(
    "/search", 
    response_model=SchoolAdminRegistrationRequestList,
    summary="List registration requests",
    response_description="Paginated list of requests"
)
@require_permissions([PermissionEnum.READ_SCHOOL_ADMIN_REGISTRATION_REQUEST])
def list_requests(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(50, ge=1, le=100, description="Maximum number of records to return"),
    status_filter: Optional[str] = Query(None, description="Filter by status"),
    country_id: Optional[int] = Query(None, ge=1, description="Filter by country ID"),
    school_id: Optional[int] = Query(None, ge=1, description="Filter by school ID"),
    search: Optional[str] = Query(None, description="Search by name or email"),
    sort_by: str = Query("created_at", description="Field to sort by"),
    sort_desc: bool = Query(True, description="Descending sort if true, ascending if false"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Lister les demandes d'enregistrement avec filtres et pagination.

    Retourne une liste paginée des demandes d'enregistrement d'administrateurs scolaires
    avec possibilité de filtrer par statut, pays, école ou terme de recherche.

    Args:
        skip (int): Nombre d'enregistrements à sauter (pagination).
        limit (int): Nombre maximum d'enregistrements à retourner (max 100).
        status_filter (Optional[str]): Filtre par statut (new, pending, approved, rejected).
        country_id (Optional[int]): Filtre par ID de pays.
        school_id (Optional[int]): Filtre par ID d'école.
        search (Optional[str]): Terme de recherche (nom ou email, min 2 caractères).
        sort_by (str): Champ de tri (par défaut 'created_at').
        sort_desc (bool): Tri descendant si True, ascendant si False.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur actuellement authentifié.

    Returns:
        SchoolAdminRegistrationRequestList: 
            Liste paginée des demandes avec métadonnées.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
    """
    validated_status = None
    if status_filter:
        try:
            validated_status = StatusRequest(status_filter)
        except ValueError:
            pass
    
    validated_search = None
    if search and len(search) >= 2:
        validated_search = search
    
    return school_admin_registration_service.SchoolAdminRegistrationRequestService.get_all(
        db, 
        skip=skip, 
        limit=limit, 
        status_filter=validated_status, 
        country_id=country_id, 
        school_id=school_id, 
        search=validated_search,
        sort_by=sort_by,
        sort_desc=sort_desc
    )

@router.get(
    "/{request_id}", 
    response_model=SchoolAdminRegistrationRequestOut,
    summary="Retrieve a request by ID",
    response_description="Request details"
)
@require_permissions([PermissionEnum.READ_SCHOOL_ADMIN_REGISTRATION_REQUEST])
def get_request(
    request_id: int = Path(..., ge=1, description="Request ID"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupérer une demande d'enregistrement par son ID.

    Retourne les détails complets d'une demande spécifique d'enregistrement
    d'administrateur scolaire, accessible seulement avec les permissions adéquates.

    Args:
        request_id (int): ID de la demande à récupérer.
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur actuellement authentifié.

    Returns:
        SchoolAdminRegistrationRequestOut: Détails complets de la demande.

    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si la demande n'existe pas
    """
    request = school_admin_registration_service.SchoolAdminRegistrationRequestService.get_by_id(
        db, request_id
    )
    
    return request

@router.put(
    "/{request_id}", 
    response_model=SchoolAdminRegistrationRequestOut,
    summary="Update a request",
    response_description="Request updated"
)
@require_permissions([PermissionEnum.UPDATE_SCHOOL_ADMIN_REGISTRATION_REQUEST])
def update_request(
    request_id: int = Path(..., ge=1, description="Request ID"),
    request_data: SchoolAdminRegistrationRequestUpdate = Body(..., description="Update data"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Mettre à jour une demande d'enregistrement existante.

    Permet de modifier les informations d'une demande d'enregistrement d'administrateur scolaire.
    Seuls les utilisateurs avec les permissions nécessaires peuvent effectuer cette action.

    Args:
        request_id (int): ID de la demande à mettre à jour.
        request_data (SchoolAdminRegistrationRequestUpdate):
            Données de mise à jour contenant :
            - status (StatusRequest): Nouveau statut de la demande
            - rejection_reason (Optional[str]): Raison de rejet si applicable
            - reviewer_comment (Optional[str]): Commentaire du modérateur
        db (Session): Session de base de données SQLAlchemy.
        current_user (User): Utilisateur effectuant la mise à jour.

    Returns:
        SchoolAdminRegistrationRequestOut: Demande mise à jour.

    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si la demande n'existe pas
            - 409 en cas de conflit de données
    """
    request = school_admin_registration_service.SchoolAdminRegistrationRequestService.get_by_id(
        db, request_id
    )
    return school_admin_registration_service.SchoolAdminRegistrationRequestService.update(
        db, request_id, request_data
    )

@router.delete(
    "/{request_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a request",
    response_description="Deletion confirmation"
)
@require_permissions([PermissionEnum.DELETE_SCHOOL_ADMIN_REGISTRATION_REQUEST])
def delete_request(
    request_id: int = Path(..., ge=1, description="Request ID"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    result = school_admin_registration_service.SchoolAdminRegistrationRequestService.delete(
        db, request_id
    )
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"message": "Request deleted successfully", "success": result.get("success", True)}
    )

@router.patch(
    "/{request_id}/status", 
    response_model=SchoolAdminRegistrationRequestOut,
    summary="Update the status of a request",
    response_description="Request with updated status"
)
@require_permissions([PermissionEnum.UPDATE_SCHOOL_ADMIN_REGISTRATION_REQUEST])
def update_request_status(
    request_id: int = Path(..., ge=1, description="Request ID"),
    new_status: StatusRequest = Body(..., description="New status"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    send_email = False
    
    request = school_admin_registration_service.SchoolAdminRegistrationRequestService.get_by_id(
        db, request_id
    )
    
    valid_transitions = {
        StatusRequest.new: [StatusRequest.accepted, StatusRequest.declined],
        StatusRequest.accepted: [StatusRequest.declined],
        StatusRequest.declined: [StatusRequest.accepted]
    }
    
    if new_status not in valid_transitions.get(request.status, []):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status transition: {request.status.value} -> {new_status.value}"
        )
    
    return school_admin_registration_service.SchoolAdminRegistrationRequestService.update_status(
        db, request_id, new_status, current_user
    )

@router.get(
    "/statistics", 
    response_model=Dict[str, Any],
    summary="Get statistics about requests",
    response_description="Request statistics"
)
@require_permissions([PermissionEnum.READ_SCHOOL_ADMIN_REGISTRATION_REQUEST])
def get_request_statistics(
    country_id: Optional[int] = Query(None, ge=1, description="Filter by country ID"),
    school_id: Optional[int] = Query(None, ge=1, description="Filter by school ID"),
    start_date: Optional[str] = Query(None, description="Start date (ISO format)"),
    end_date: Optional[str] = Query(None, description="End date (ISO format)"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    return school_admin_registration_service.SchoolAdminRegistrationRequestService.get_statistics(
        db, country_id=country_id, school_id=school_id, start_date=start_date, end_date=end_date
    )

@router.get(
    "/by-email/{email}", 
    response_model=SchoolAdminRegistrationRequestOut,
    summary="Search for a request by email",
    response_description="Request details matching the email"
)
@require_permissions([PermissionEnum.READ_SCHOOL_ADMIN_REGISTRATION_REQUEST])
def get_request_by_email(
    email: str = Path(..., description="Email address to search"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    return school_admin_registration_service.SchoolAdminRegistrationRequestService.get_by_email(
        db, email
    )

@router.post(
    "/batch-status-update", 
    response_model=Dict[str, Any],
    summary="Update the status of multiple requests",
    response_description="Batch update result"
)
@require_permissions([PermissionEnum.UPDATE_SCHOOL_ADMIN_REGISTRATION_REQUEST])
def batch_update_status(
    request_ids: List[int] = Body(..., description="List of request IDs"),
    new_status: StatusRequest = Body(..., description="New status to apply"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    send_email = False
    
    if not request_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The list of IDs cannot be empty"
        )
    
    results = school_admin_registration_service.SchoolAdminRegistrationRequestService.batch_update_status(
        db, request_ids, new_status, send_email
    )
    
    return {
        "total": len(request_ids),
        "successful": results["successful"],
        "failed": results["failed"],
        "errors": results["errors"]
    }

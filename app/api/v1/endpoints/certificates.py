from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.decorators.v1.permissions import require_permissions
from app.services.v1 import certificate_service
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.schemas.v1 import certificate as certificate_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/certificates")


@router.post("/", response_model=certificate_schemas.Certificate)
@require_permissions([PermissionEnum.CREATE_CERTIFICATE])
def create_certificate(
    certificate: certificate_schemas.CertificateInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Crée un nouveau contenu de certificat.

    Cette fonction permet de générer un nouveau modèle de certificat avec des variables personnalisables.
    Nécessite la permission CREATE_CERTIFICATE.

    Args:
        certificate (CertificateInput): 
            - title (str): Titre du certificat
            - body (str): Corps du certificat avec variables:
                {school_site_name}, {designation}, {student_name}, {identity_number},
                {birth_place}, {date_of_birth}, {nationality}, {filiere_name},
                {formation_duration}, {training_level}, {session}, {issue_date}
            - footer (str): Pied de page avec variables:
                {school_site_name}, {email}, {phone}, {website}, {address}
            - issue_date (date): Date d'émission
        db (Session): Session SQLAlchemy injectée comme dépendance.
        current_user (User): Utilisateur authentifié extrait du token.

    Returns:
        Certificate: Le certificat nouvellement créé avec son ID.

    Raises:
        HTTPException: 
            - 403 si permissions insuffisantes
            - 400 si données invalides
    """
    return certificate_service.create_certificate(db=db, certificate=certificate)


@router.get("/", response_model=list[certificate_schemas.Certificate])
@require_permissions([
  PermissionEnum.READ_CERTIFICATE, 
  PermissionEnum.READ_CERTIFICATE_SA,
  PermissionEnum.READ_STUDENT_CERTIFICATE, 
  PermissionEnum.READ_STUDENT_CERTIFICATE_SA
  
], _or=True)
def read_certificates(
    search: Optional[str] = "",
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupère la liste des certificats avec pagination.

    Cette fonction retourne tous les certificats avec possibilité de filtrage et pagination.
    Nécessite une des permissions: READ_CERTIFICATE, READ_CERTIFICATE_SA,
    READ_STUDENT_CERTIFICATE ou READ_STUDENT_CERTIFICATE_SA.

    Args:
        search (str, optional): Terme de recherche pour filtrer les certificats.
        skip (int, optional): Nombre d'enregistrements à sauter (défaut: 0).
        limit (int, optional): Nombre maximum d'enregistrements à retourner (défaut: 10).
        db (Session): Session SQLAlchemy injectée comme dépendance.
        current_user (User): Utilisateur authentifié extrait du token.

    Returns:
        List[Certificate]: Liste des certificats correspondants aux critères.

    Raises:
        HTTPException: 
            - 403 si permissions insuffisantes
            - 500 en cas d'erreur interne
    """
    certificates = certificate_service.get_certificates(db, search=search, skip=skip, limit=limit)
    return certificates


@router.get("/{certificate_id}", response_model=certificate_schemas.Certificate)
@require_permissions([PermissionEnum.READ_CERTIFICATE])
def read_certificate(
    certificate_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupère un certificat spécifique par son ID.

    Cette fonction retourne les détails complets d'un certificat existant.
    Nécessite la permission READ_CERTIFICATE.

    Args:
        certificate_id (int): ID du certificat à récupérer.
        db (Session): Session SQLAlchemy injectée comme dépendance.
        current_user (User): Utilisateur authentifié extrait du token.

    Returns:
        Certificate: Le certificat correspondant à l'ID fourni.

    Raises:
        HTTPException: 
            - 404 si le certificat n'est pas trouvé
            - 403 si permissions insuffisantes
    """
    return certificate_service.get_certificate(db, certificate_id=certificate_id)


@router.put("/{certificate_id}", response_model=certificate_schemas.Certificate)
@require_permissions([PermissionEnum.UPDATE_CERTIFICATE])
def update_certificate(
    certificate_id: int,
    certificate: certificate_schemas.CertificateInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Met à jour un certificat existant.

    Cette fonction permet de modifier le contenu d'un certificat (titre, corps, pied de page).
    Nécessite la permission UPDATE_CERTIFICATE.

    Args:
        certificate_id (int): ID du certificat à modifier.
        certificate (CertificateInput): 
            - title (str): Nouveau titre
            - body (str): Nouveau contenu avec variables
            - footer (str): Nouveau pied de page avec variables
            - issue_date (date): Nouvelle date d'émission
        db (Session): Session SQLAlchemy injectée comme dépendance.
        current_user (User): Utilisateur authentifié extrait du token.

    Returns:
        Certificate: Le certificat mis à jour.

    Raises:
        HTTPException: 
            - 404 si le certificat n'est pas trouvé
            - 403 si permissions insuffisantes
            - 400 si données invalides
    """
    return certificate_service.update_certificate(
        db=db, certificate_id=certificate_id, certificate=certificate
    )


@router.delete("/{certificate_id}")
@require_permissions([PermissionEnum.DELETE_CERTIFICATE])
def delete_certificate(
    certificate_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Supprime un certificat par son ID.

    Cette fonction efface définitivement un contenu de certificat existant.
    Nécessite la permission DELETE_CERTIFICATE.

    Args:
        certificate_id (int): ID du certificat à supprimer.
        db (Session): Session SQLAlchemy injectée comme dépendance.
        current_user (User): Utilisateur authentifié extrait du token.

    Returns:
        Certificate: Le certificat qui a été supprimé.

    Raises:
        HTTPException: 
            - 404 si le certificat n'est pas trouvé
            - 403 si permissions insuffisantes
            - 500 en cas d'erreur lors de la suppression
    """
    return certificate_service.delete_certificate(db=db, certificate_id=certificate_id)

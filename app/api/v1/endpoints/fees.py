from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.decorators.v1.permissions import require_permissions
from app.services.v1 import fee_service
from app.utils.auth import get_current_user
from app.utils.database import get_db
from app.schemas.v1 import fee as fee_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/fees")


@router.post("/", response_model=fee_schemas.Fee)
@require_permissions([PermissionEnum.CREATE_FEE])
def create_new_fee(
    fee: fee_schemas.FeeInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Crée un nouveau type de frais académique.
    
    Cette fonction permet aux administrateurs de définir de nouveaux frais
    (scolarité, inscription, etc.) dans le système.
    Nécessite la permission CREATE_FEE.
    
    Args:
        fee (FeeInput): Données du frais contenant :
            - name (str): Nom du frais (ex: "Frais de scolarité")
            - amount (float): Montant en devise locale
            - category (str): Catégorie (TUITION, REGISTRATION, etc.)
            - applicable_to (List[str]): Programmes/formations concernés
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        Fee: L'objet frais créé avec son ID.
    
    Raises:
        HTTPException:
            - 400: Si les données sont invalides
            - 401: Si non authentifié
            - 403: Si permissions insuffisantes
    """
    return fee_service.create_fee(db=db, fee_request=fee)


@router.get("/", response_model=list[fee_schemas.Fee])
@require_permissions([PermissionEnum.READ_FEES])
def read_fees(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère la liste des frais académiques avec pagination.
    
    Retourne tous les types de frais enregistrés dans le système.
    Nécessite la permission READ_FEES.
    
    Args:
        skip (int, optional): Nombre d'enregistrements à sauter (pagination).
        limit (int, optional): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        List[Fee]: Liste paginée des frais académiques.
    
    Raises:
        HTTPException:
            - 401: Si non authentifié
            - 403: Si permissions insuffisantes
    """
    fees = fee_service.get_fees(db=db, skip=skip, limit=limit)
    return fees


@router.post("/student", response_model=list[fee_schemas.FeePaymentStatus])
def search_student_fees(
    search_fee: fee_schemas.SearchFeesInput,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db)
):
    """
    Recherche les frais d'un étudiant selon des critères spécifiques.
    
    Permet de consulter les frais applicables à un étudiant particulier
    ou un groupe d'étudiants selon divers filtres.
    
    Args:
        search_fee (SearchFeesInput): Critères de recherche contenant :
            - student_id (int, optional): ID de l'étudiant
            - program_id (int, optional): ID du programme
            - status (str, optional): Statut de paiement
        skip (int, optional): Pagination - nombre à sauter.
        limit (int, optional): Pagination - nombre maximum à retourner.
        db (Session): Session SQLAlchemy pour accès DB.
    
    Returns:
        List[FeePaymentStatus]: Liste des frais avec statut de paiement.
    
    Raises:
        HTTPException:
            - 400: Si les critères sont invalides
    """
    student_fees = fee_service.search_student_fees(db=db, search_fee=search_fee, skip=skip, limit=limit)
    return student_fees


@router.post("/search", response_model=list[fee_schemas.Fee])
# @require_permissions([PermissionEnum.READ_FEES, PermissionEnum.READ_PAYMENT], _or=True)
def search_fees(
    search_fee: fee_schemas.SearchFeesInput,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
):
    """
    Recherche des frais académiques selon des critères.
    
    Permet de filtrer les frais par catégorie, programme applicable, etc.
    
    Args:
        search_fee (SearchFeesInput): Critères de recherche contenant :
            - category (str, optional): Catégorie de frais
            - applicable_to (List[str], optional): Programmes concernés
            - min_amount (float, optional): Montant minimum
            - max_amount (float, optional): Montant maximum
        skip (int, optional): Pagination - nombre à sauter.
        limit (int, optional): Pagination - nombre maximum à retourner.
        db (Session): Session SQLAlchemy pour accès DB.
    
    Returns:
        List[Fee]: Liste des frais correspondant aux critères.
    
    Raises:
        HTTPException:
            - 400: Si les critères sont invalides
    """
    return fee_service.search_fees(db=db, search_fee=search_fee, skip=skip, limit=limit)


@router.get("/{fee_id}", response_model=fee_schemas.Fee)
@require_permissions([PermissionEnum.READ_FEES])
def read_fee(
    fee_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les détails d'un frais académique spécifique par son ID.
    
    Permet de consulter les informations complètes d'un frais enregistré.
    Nécessite la permission READ_FEES.
    
    Args:
        fee_id (int): ID unique du frais.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        Fee: Objet contenant tous les détails du frais (montant, catégorie, etc.).
    
    Raises:
        HTTPException:
            - 401: Si non authentifié
            - 403: Si permissions insuffisantes
            - 404: Si le frais n'existe pas
    """
    return fee_service.get_fee(db=db, fee_id=fee_id)


@router.put("/{fee_id}", response_model=fee_schemas.Fee)
@require_permissions([PermissionEnum.UPDATE_FEE])
def update_fee(
    fee_id: int,
    fee: fee_schemas.FeeInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Met à jour un frais académique existant.
    
    Permet de modifier les informations d'un frais (montant, catégorie, etc.).
    Nécessite la permission UPDATE_FEE.
    
    Args:
        fee_id (int): ID du frais à modifier.
        fee (FeeInput): Nouvelles données du frais.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        Fee: Objet frais mis à jour.
    
    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Frais introuvable
    """
    return fee_service.update_fee(db=db, fee_id=fee_id, fee=fee)


@router.delete("/{fee_id}")
@require_permissions([PermissionEnum.DELETE_FEE])
def delete_fee(
    fee_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Supprime définitivement un frais académique du système.
    
    Cette action est irréversible et supprime toutes les références au frais.
    Nécessite la permission DELETE_FEE.
    
    Args:
        fee_id (int): ID du frais à supprimer.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        dict: Confirmation avec status_code 204.
    
    Raises:
        HTTPException:
            - 401: Si non authentifié
            - 403: Si permissions insuffisantes
            - 404: Si le frais n'existe pas
            - 409: Si des paiements sont associés à ce frais
    """
    return fee_service.delete_fee(db=db, fee_id=fee_id)

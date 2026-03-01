from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.decorators.v1.permissions import require_permissions
from app.services.v1 import student_certificate_service
from app.utils.database import get_db
from app.schemas.v1 import student_certificate as student_certificate_schemas
from app.schemas.v1 import student as student_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.auth import get_current_user, get_current_student
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/student_certificates")


@router.post("/", response_model=List[student_certificate_schemas.StudentCertificate])
@require_permissions([PermissionEnum.CREATE_STUDENT_CERTIFICATE])
def create_student_certificate(
    student_certificate: student_certificate_schemas.StudentCertificateInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Crée un nouveau certificat étudiant.
    
    Cette fonction permet de générer et enregistrer un certificat officiel
    pour un étudiant, avec tous les détails requis (titre, contenu, dates).
    
    Args:
        student_certificate (StudentCertificateInput): Données du certificat contenant :
            - student_id: ID de l'étudiant
            - certificate_type: Type de certificat
            - issue_date: Date d'émission
            - content: Contenu personnalisé
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        List[StudentCertificate]: Liste contenant le certificat créé avec :
            - id: Identifiant unique
            - student_id: Référence à l'étudiant
            - certificate_data: Données complètes du certificat
            - created_at: Date de création
    
    Raises:
        HTTPException:
            - 400 si les données sont incomplètes ou invalides
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 404 si l'étudiant n'existe pas
            - 500 en cas d'erreur interne du serveur
    """
    return student_certificate_service.create_student_certificate(
        db=db, student_certificate=student_certificate
    )


@router.get("/", response_model=List[student_certificate_schemas.StudentCertificate])
@require_permissions([PermissionEnum.READ_STUDENT_CERTIFICATE, PermissionEnum.READ_STUDENT_CERTIFICATE_SA], _or=True)
def read_student_certificates(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère la liste des certificats étudiants avec pagination.
    
    Cette fonction permet aux administrateurs de consulter l'ensemble
    des certificats générés dans le système, avec prise en charge de la pagination.
    
    Args:
        skip (Optional[int]): Nombre d'enregistrements à sauter (pour pagination).
        limit (Optional[int]): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        List[StudentCertificate]: Liste des certificats avec :
            - id: Identifiant unique
            - student: Informations sur l'étudiant
            - certificate_type: Type de certificat
            - issue_date: Date d'émission
            - status: Statut de validation
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 500 en cas d'erreur interne du serveur
    """
    student_certificates = student_certificate_service.get_student_certificates(
        db, skip=skip, limit=limit
    )
    return student_certificates


@router.get("/student", response_model=List[student_certificate_schemas.StudentCertificate])
def read_student_certificates_by_current_student(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student)
):
    """
    Récupère les certificats de l'étudiant actuellement authentifié.
    
    Cette fonction permet à un étudiant de consulter ses propres certificats,
    avec prise en charge de la pagination.
    
    Args:
        skip (Optional[int]): Nombre d'enregistrements à sauter (pour pagination).
        limit (Optional[int]): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_student (student_schemas.Student): Étudiant authentifié.
    
    Returns:
        List[StudentCertificate]: Liste des certificats de l'étudiant avec :
            - id: Identifiant unique
            - certificate_type: Type de certificat
            - issue_date: Date d'émission
            - download_url: Lien de téléchargement
            - is_valid: Statut de validité
    
    Raises:
        HTTPException:
            - 401 si l'étudiant n'est pas authentifié
            - 500 en cas d'erreur interne du serveur
    """
    student_certificates = student_certificate_service.get_student_certificates(
        db, skip=skip, limit=limit, student_id=current_student.id
    )
    return student_certificates


@router.post("/search", response_model=List[student_certificate_schemas.StudentCertificate])
@require_permissions([
  PermissionEnum.READ_STUDENT_CERTIFICATE, 
  PermissionEnum.READ_STUDENT_CERTIFICATE_SA
], _or=True)
def search_student_certificates(
    search_student_certificate: student_certificate_schemas.SearchStudentCertificatesInput,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Effectue une recherche avancée parmi les certificats étudiants.
    
    Cette fonction permet de filtrer les certificats selon divers critères
    (étudiant, type, date, statut) avec prise en charge de la pagination.
    
    Args:
        search_student_certificate (SearchStudentCertificatesInput): Critères de recherche contenant :
            - student_id: ID de l'étudiant (optionnel)
            - certificate_type: Type de certificat (optionnel)
            - date_range: Plage de dates (optionnel)
            - status: Statut de validation (optionnel)
        skip (Optional[int]): Nombre d'enregistrements à sauter (pour pagination).
        limit (Optional[int]): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        List[StudentCertificate]: Liste des certificats correspondants aux critères avec :
            - id: Identifiant unique
            - student: Informations sur l'étudiant
            - certificate_type: Type de certificat
            - issue_date: Date d'émission
            - status: Statut de validation
    
    Raises:
        HTTPException:
            - 400 si les critères de recherche sont invalides
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 500 en cas d'erreur interne du serveur
    """
    student_certificates = student_certificate_service.search_student_certificates(
        db,
        search_student_certificate=search_student_certificate,
        current_user=current_user,
        skip=skip,
        limit=limit,
    )
    return student_certificates


@router.get("/{student_certificate_id}", response_model=student_certificate_schemas.StudentCertificate)
def read_student_certificate(
    student_certificate_id: int,
    db: Session = Depends(get_db)
):
    """
    Récupère un certificat étudiant spécifique par son ID.
    
    Cette fonction permet de consulter les détails complets d'un certificat
    étudiant existant en utilisant son identifiant unique.
    
    Args:
        student_certificate_id (int): Identifiant unique du certificat.
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
    
    Returns:
        student_certificate_schemas.StudentCertificate: Objet contenant :
            - id: Identifiant unique
            - student: Informations sur l'étudiant
            - certificate_data: Contenu complet du certificat
            - created_at: Date de création
            - verification_code: Code de vérification
    
    Raises:
        HTTPException:
            - 404 si le certificat n'existe pas
            - 500 en cas d'erreur interne du serveur
    """
    return student_certificate_service.get_student_certificate(
        db, student_certificate_id=student_certificate_id
    )


@router.delete("/{student_certificate_id}")
@require_permissions([PermissionEnum.DELETE_STUDENT_CERTIFICATE, PermissionEnum.DELETE_STUDENT_CERTIFICATE_SA], _or=True)
def delete_student_certificate(
    student_certificate_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Supprime un certificat étudiant par son ID.
    
    Cette fonction permet aux administrateurs de supprimer définitivement
    un certificat étudiant du système. Nécessite des permissions spécifiques.
    
    Args:
        student_certificate_id (int): Identifiant unique du certificat à supprimer.
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_user (user_schemas.User): Utilisateur authentifié effectuant la requête.
    
    Returns:
        dict: Confirmation de suppression contenant :
            - success: Booléen indiquant le succès
            - deleted_id: ID du certificat supprimé
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 404 si le certificat n'existe pas
            - 500 en cas d'erreur interne du serveur
    """
    return student_certificate_service.delete_student_certificate(
        db=db, student_certificate_id=student_certificate_id
    )


@router.get("/generate_certificate/{student_certificate_id}")
def generate_certificate(
    student_certificate_id: int,
    token: str,
    db: Session = Depends(get_db)
):
    """
    Génère un certificat étudiant au format PDF.
    
    Cette fonction produit une version PDF téléchargeable d'un certificat
    étudiant existant, après validation du token d'accès.
    
    Args:
        student_certificate_id (int): Identifiant unique du certificat.
        token (str): Token d'accès pour validation de sécurité.
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
    
    Returns:
        FileResponse: Fichier PDF contenant le certificat généré avec :
            - En-tête et pied de page officiels
            - Contenu personnalisé du certificat
            - Signature numérique
    
    Raises:
        HTTPException:
            - 400 si le token est invalide
            - 404 si le certificat n'existe pas
            - 500 en cas d'erreur de génération
    """
    return student_certificate_service.generate_certificate(
        db=db, student_certificate_id=student_certificate_id, token=token
    )
    
@router.post("/verify_code", response_model=student_certificate_schemas.StudentCertificate)
def verify_code(
    data: student_certificate_schemas.CodeVerificationRequest,
    db: Session = Depends(get_db)
):
    """
    Vérifie l'authenticité d'un certificat étudiant via son code de vérification.
    
    Cette fonction permet de valider qu'un certificat existe bien dans le système
    et qu'il est authentique en utilisant son code de vérification unique.
    
    Args:
        data (CodeVerificationRequest): Requête contenant :
            - code: Code de vérification à valider
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
    
    Returns:
        student_certificate_schemas.StudentCertificate: Certificat vérifié contenant :
            - id: Identifiant unique
            - student: Informations sur l'étudiant
            - verification_status: Statut de validation
            - verification_date: Date de vérification
    
    Raises:
        HTTPException:
            - 400 si le code est invalide ou manquant
            - 404 si aucun certificat ne correspond au code
            - 500 en cas d'erreur interne du serveur
    """
    return student_certificate_service.verify_code(
        db=db, code=data.code
    )

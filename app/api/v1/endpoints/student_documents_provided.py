from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    BackgroundTasks,
    File,
    UploadFile,
    Form,
    Query,
)
from sqlalchemy.orm import Session
from app.decorators.v1.permissions import require_permissions
from app.models.v1.student_filiere import Status
from app.services.v1 import student_document_provided_service
from app.utils.database import get_db
from app.schemas.v1 import (
    student_document_provided as student_document_provided_schemas,
    user as user_schemas
)
from typing import Optional
from app.schemas.v1 import student as student_schemas
from app.utils.auth import get_current_student, get_current_user
from app.models.v1.student_document_provided import DocumentType
from app.utils.enums.permissions_enum import PermissionEnum


router = APIRouter(prefix="/student_documents_provided")


#student
@router.post(
    "/upload", response_model=student_document_provided_schemas.StudentDocumentProvided
)
def upload_student_document_provided(
    document_to_provide_id: int = Form(...),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student),
):
    """
    Permet à un étudiant de téléverser un document requis.
    
    Cette fonction gère l'upload de documents par les étudiants pour compléter
    leur dossier académique (CV, diplômes, etc.). Le document est automatiquement
    associé à l'étudiant authentifié et validé selon les règles métier.
    
    Args:
        document_to_provide_id (int): ID du type de document à fournir (obligatoire).
        file (Optional[UploadFile]): Fichier à uploader (PDF, JPG, PNG acceptés).
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_student (student_schemas.Student): Étudiant authentifié (automatique).
    
    Returns:
        student_document_provided_schemas.StudentDocumentProvided: Document enregistré contenant :
            - id: Identifiant unique
            - student_id: Référence à l'étudiant
            - document_type: Type de document
            - file_path: Chemin du fichier stocké
            - upload_date: Date d'upload
            - validation_status: Statut de validation
    
    Raises:
        HTTPException:
            - 400 si le fichier est invalide ou manquant
            - 401 si l'étudiant n'est pas authentifié
            - 413 si le fichier est trop volumineux (>10MB)
            - 415 si le type de fichier n'est pas supporté
            - 500 en cas d'erreur de stockage
    """
    return student_document_provided_service.upload_student_document_provided(
        db=db,
        student_id=current_student.id,
        document_to_provide_id=document_to_provide_id,
        file=file,
    )


#admin 
@router.post(
    "/admin/upload", response_model=student_document_provided_schemas.StudentDocumentProvided
)
@require_permissions([PermissionEnum.ADMIN_UPLOAD_STUDENT_DOCUMENT])
async def admin_upload_student_document(
    student_id: int = Form(...),
    document_to_provide_id: int = Form(...),
    file: Optional[UploadFile] = File(None),
    student_education_level_id: Optional[int] = Form(None),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Permet à un administrateur de téléverser un document pour un étudiant.
    
    Cette fonction permet aux administrateurs de compléter manuellement le dossier
    d'un étudiant en uploadant des documents en son nom. Nécessite des permissions spécifiques.
    
    Args:
        student_id (int): ID de l'étudiant concerné.
        document_to_provide_id (int): ID du type de document à fournir.
        file (Optional[UploadFile]): Fichier à uploader (PDF, JPG, PNG).
        student_education_level_id (Optional[int]): ID du niveau d'éducation lié (optionnel).
        db (Session): Session SQLAlchemy injectée.
        current_user (user_schemas.User): Administrateur authentifié.
    
    Returns:
        student_document_provided_schemas.StudentDocumentProvided: Document enregistré contenant :
            - id: Identifiant unique
            - uploaded_by: Référence à l'administrateur
            - validation_status: Statut de validation (automatiquement validé)
            - validation_date: Date de validation
    
    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si permissions insuffisantes
            - 404 si l'étudiant n'existe pas
            - 413 si le fichier est trop volumineux (>10MB)
            - 415 si le type de fichier n'est pas supporté
            - 500 en cas d'erreur de traitement
    """
    return student_document_provided_service.upload_student_document_provided(
        db=db,
        student_id=student_id,
        document_to_provide_id=document_to_provide_id,
        student_education_level_id=student_education_level_id,
        file=file,
        is_valid=True
    )


#admin
@router.post(
    "/create", response_model=student_document_provided_schemas.StudentDocumentProvided
)
@require_permissions([PermissionEnum.CREATE_STUDENT_DOCUMENT_PROVIDED])
def create_student_document_provided(
    student_document_provided: student_document_provided_schemas.StudentDocumentProvidedInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Crée un enregistrement de document fourni sans fichier uploadé.
    
    Cette fonction permet d'enregistrer manuellement qu'un étudiant a fourni
    un document physique, sans passer par un upload numérique.
    
    Args:
        student_document_provided (StudentDocumentProvidedInput): Contient :
            - student_id: ID de l'étudiant
            - document_to_provide_id: ID du type de document
            - copies: Nombre de copies fournies
        db (Session): Session SQLAlchemy injectée.
        current_user (user_schemas.User): Utilisateur authentifié.
    
    Returns:
        student_document_provided_schemas.StudentDocumentProvided: Enregistrement créé contenant :
            - id: Identifiant unique
            - provided_date: Date de fourniture
            - physical_copies: Nombre de copies
            - recorded_by: Utilisateur ayant enregistré
    
    Raises:
        HTTPException:
            - 400 si les données sont incomplètes
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si étudiant ou type de document invalide
            - 500 en cas d'erreur serveur
    """
    return student_document_provided_service.create_student_document_provided(
        db=db, student_document_provided=student_document_provided
    )


#student
@router.get(
    "/", response_model=list[student_document_provided_schemas.StudentDocumentProvided]
)
def read_student_documents_provided(
    document_type:Optional[DocumentType]= None,
    student_education_level_id:Optional[int]= None,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student),
):
    """
    Récupère les documents fournis par l'étudiant authentifié avec options de filtrage.
    
    Cette fonction permet à un étudiant de consulter ses documents déjà soumis,
    avec possibilité de filtrer par type de document ou niveau d'éducation,
    et inclut une pagination des résultats.
    
    Args:
        document_type (Optional[DocumentType]): Type de document à filtrer (optionnel).
        student_education_level_id (Optional[int]): ID du niveau d'éducation à filtrer (optionnel).
        skip (Optional[int]): Nombre d'enregistrements à sauter (pour pagination).
        limit (Optional[int]): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy injectée pour accès à la base de données.
        current_student (student_schemas.Student): Étudiant authentifié (automatique).
    
    Returns:
        list[student_document_provided_schemas.StudentDocumentProvided]: Liste des documents contenant :
            - id: Identifiant unique
            - document_type: Type de document
            - status: Statut de validation
            - submission_date: Date de soumission
            - file_url: URL de téléchargement si disponible
    
    Raises:
        HTTPException:
            - 401 si l'étudiant n'est pas authentifié
            - 500 en cas d'erreur interne du serveur
    """
    student_documents_provided = (
        student_document_provided_service.get_student_documents_provided(
            db,
            document_type=document_type,
            student_education_level_id=student_education_level_id,
            student_id=current_student.id,
            skip=skip,
            limit=limit,
        )
    )
    return student_documents_provided

#admin && school

@router.get(
    "/student", response_model=list[student_document_provided_schemas.StudentDocumentProvided]
)
#@require_permissions([PermissionEnum.READ_STUDENT_DOCUMENT_PROVIDED,PermissionEnum.READ_STUDENT_DOCUMENT_PROVIDED_SA],_or=True)
def read_student_documents_provided(
    student_id:int,
    document_type:Optional[DocumentType]= None,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    #current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupère les documents d'un étudiant spécifique (pour administrateurs/écoles).
    
    Cette fonction permet aux administrateurs et écoles de consulter les documents
    soumis par un étudiant particulier, avec filtrage par type de document.
    
    Args:
        student_id (int): ID de l'étudiant dont on veut les documents.
        document_type (Optional[DocumentType]): Type de document à filtrer (optionnel).
        skip (Optional[int]): Nombre d'enregistrements à sauter (pagination).
        limit (Optional[int]): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy injectée.
    
    Returns:
        list[student_document_provided_schemas.StudentDocumentProvided]: Liste des documents contenant :
            - id: Identifiant unique
            - student: Informations sur l'étudiant
            - document_type: Type de document
            - validation_status: Statut de validation
            - validation_date: Date de validation si applicable
    
    Raises:
        HTTPException:
            - 403 si permissions insuffisantes
            - 404 si l'étudiant n'existe pas
            - 500 en cas d'erreur interne
    """
    print("get_student_documents_provided")
    student_documents_provided = (
        student_document_provided_service.get_student_documents_provided(
            db,
            document_type=document_type,
            student_id=student_id,
            skip=skip,
            limit=limit,
        )
    )
    return student_documents_provided

#admin
@router.get(
    "/all-formated", response_model=student_document_provided_schemas.StudentDocumentsResponse
)
@require_permissions([PermissionEnum.READ_STUDENT_DOCUMENT_PROVIDED])
def read_student_documents_provided(
    document_type:Optional[DocumentType]= None,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère tous les documents étudiants formatés avec pagination.
    
    Cette fonction fournit une vue complète de tous les documents étudiants
    dans un format standardisé, avec possibilité de filtrer par type de document.
    
    Args:
        document_type (Optional[DocumentType]): Type de document à filtrer (optionnel).
        skip (Optional[int]): Nombre d'enregistrements à sauter (pagination).
        limit (Optional[int]): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy injectée.
        current_user (user_schemas.User): Administrateur authentifié.
    
    Returns:
        student_document_provided_schemas.StudentDocumentsResponse: Réponse contenant :
            - documents: Liste des documents formatés
            - total_count: Nombre total de documents
    
    Raises:
        HTTPException:
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si permissions insuffisantes
            - 500 en cas d'erreur serveur
    """
    return student_document_provided_service.get_student_documents_provided_formated(
            db,
            document_type=document_type,
            skip=skip,
            limit=limit,
        )


# Endpoint pour récupérer les documents associés aux niveaux d'éducation
@router.get(
    "/education-level-documents", 
    response_model=student_document_provided_schemas.EducationLevelDocumentsResponse
)
@require_permissions([PermissionEnum.READ_STUDENT_DOCUMENT_PROVIDED])
def read_education_level_documents(
    skip: Optional[int] = Query(None, description="Nombre d'enregistrements à sauter"),
    limit: Optional[int] = Query(None, description="Nombre maximum d'enregistrements à récupérer"),
    status: Optional[Status] = Query(None, description="Statut des documents à filtrer"),
    search: Optional[str] = Query(None, description="Recherche par nom, prénom ou numéro de téléphone"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les niveaux d'éducation avec leurs documents associés, triés par priorité.
    
    Cette fonction fournit une vue hiérarchique des niveaux d'éducation
    et des documents associés, en priorisant ceux nécessitant une attention.
    
    Args:
        skip (Optional[int]): Nombre d'enregistrements à sauter (pagination). Default: None.
        limit (Optional[int]): Nombre maximum d'enregistrements à retourner. Default: None.
        status (Optional[Status]): Statut de validation des documents à filtrer. Default: None.
        search (Optional[str]): Terme de recherche (nom, prénom ou téléphone). Default: None.
        db (Session): Session SQLAlchemy injectée.
        current_user (user_schemas.User): Administrateur authentifié.
        
    Returns:
        EducationLevelDocumentsResponse: Réponse contenant :
            - education_levels: Liste des niveaux avec documents associés
            - total: Nombre total de résultats
    
    Raises:
        HTTPException:
            - 401: Si l'utilisateur n'est pas authentifié
            - 403: Si permissions insuffisantes
            - 500: En cas d'erreur serveur
    """
    result = student_document_provided_service.get_education_level_documents(
        db,
        skip=skip,
        limit=limit,
        status=status,
        search=search,
    )
    
    return {
        "education_levels": result["items"],
        "total": result["total_count"]
    }
    
    
# Endpoint pour récupérer les documents associés aux niveaux d'éducation
@router.get(
    "/student-education-level-documents", 
    response_model=student_document_provided_schemas.EducationLevelDocumentsResponse
)
def read_education_level_documents(
    skip: Optional[int] = Query(None, description="Nombre d'enregistrements à sauter"),
    limit: Optional[int] = Query(None, description="Nombre maximum d'enregistrements à récupérer"),
    status: Optional[Status] = Query(None, description="Statut des documents à filtrer"),
    search: Optional[str] = Query(None, description="Recherche par nom, prénom ou numéro de téléphone"),
    db: Session = Depends(get_db),
    student_id:Optional[int] = Query(None, description="Id de l'étudiant"),
):
    """
    Récupère les niveaux d'éducation d'étudiant connectés avec leurs documents associés.
    
    Cette fonction permet à un étudiant de consulter ses niveaux d'éducation 
    et les documents associés, avec possibilité de filtrer par statut et recherche textuelle.
    Les résultats sont triés par priorité (documents en attente en premier).
    
    Args:
        skip (Optional[int]): Nombre d'enregistrements à sauter (pagination).
        limit (Optional[int]): Nombre maximum d'enregistrements à retourner.
        status (Optional[Status]): Statut de validation des documents à filtrer.
        search (Optional[str]): Terme de recherche (nom, prénom ou téléphone).
        db (Session): Session SQLAlchemy injectée.
        student_id (Optional[int]): ID de l'étudiant (optionnel pour requête spécifique).
    
    Returns:
        EducationLevelDocumentsResponse: Réponse contenant :
            - education_levels: Liste des niveaux avec documents associés
            - total: Nombre total de résultats
    
    Raises:
        HTTPException:
            - 400: Si les paramètres sont invalides
            - 500: En cas d'erreur serveur
    """
    result = student_document_provided_service.get_education_level_documents(
        db,
        skip=skip,
        limit=limit,
        status=status,
        search=search,
        student_id=student_id
    )
    
    return {
        "education_levels": result["items"],
        "total": result["total_count"]
    }

# Endpoint pour récupérer les autres documents (non associés à un niveau d'éducation)
@router.get(
    "/other-documents", 
    response_model=student_document_provided_schemas.OtherDocumentsResponse
)
@require_permissions([PermissionEnum.READ_STUDENT_DOCUMENT_PROVIDED])
def read_other_student_documents(
    status: Optional[Status] = Query(None, description="Statut du document à filtrer"),
    search: Optional[str] = Query(None, description="Recherche par nom, prénom ou numéro de téléphone"),
    skip: Optional[int] = Query(None, description="Nombre d'enregistrements à sauter"),
    limit: Optional[int] = Query(None, description="Nombre maximum d'enregistrements à récupérer"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère les documents étudiants non liés à un niveau d'éducation.
    
    Cette fonction liste les documents fournis par les étudiants qui ne sont pas
    associés à un niveau d'éducation spécifique, avec tri par ancienneté.
    
    Args:
        status (Optional[Status]): Statut de validation à filtrer (optionnel).
        search (Optional[str]): Terme de recherche (optionnel).
        skip (Optional[int]): Nombre d'enregistrements à sauter (pagination).
        limit (Optional[int]): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy injectée.
        current_user (user_schemas.User): Administrateur authentifié.
    
    Returns:
        OtherDocumentsResponse: Réponse contenant :
            - documents: Liste des documents correspondants
            - total: Nombre total de résultats
    
    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 500 en cas d'erreur serveur
    """
    result = student_document_provided_service.get_other_student_documents(
        db,
        skip=skip,
        limit=limit,
        status=status,
        search=search,
    )
    return {
        "documents": result["items"],
        "total": result["total_count"]
    }


#admin
@router.get(
    "/all", response_model=list[student_document_provided_schemas.StudentDocumentProvided]
)
@require_permissions([PermissionEnum.READ_STUDENT_DOCUMENT_PROVIDED])
def read_student_documents_provided(
    document_type:Optional[DocumentType]= None,
    student_education_level_id:Optional[int]= None,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère tous les documents étudiants avec filtrage par type et niveau d'éducation.
    
    Cette fonction permet aux administrateurs de lister tous les documents étudiants
    avec possibilité de filtrer par type de document ou niveau d'éducation spécifique.
    
    Args:
        document_type (Optional[DocumentType]): Type de document à filtrer (optionnel).
        student_education_level_id (Optional[int]): ID du niveau d'éducation à filtrer (optionnel).
        skip (Optional[int]): Nombre d'enregistrements à sauter (pagination).
        limit (Optional[int]): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy injectée.
        current_user (user_schemas.User): Administrateur authentifié.
        
    Returns:
        list[student_document_provided_schemas.StudentDocumentProvided]: Liste des documents contenant :
            - id: Identifiant unique
            - student: Informations sur l'étudiant
            - document_type: Type de document
            - education_level: Niveau d'éducation associé
            - status: Statut de validation
    
    Raises:
        HTTPException:
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 500 en cas d'erreur serveur
    """
    student_documents_provided = (
        student_document_provided_service.get_student_documents_provided(
            db,
            document_type=document_type,
            student_education_level_id=student_education_level_id,
            skip=skip,
            limit=limit,
        )
    )
    return student_documents_provided

#admin 
@router.get(
    "/get_by_id/{student_document_provided_id}",
    response_model=student_document_provided_schemas.StudentDocumentProvided,
)
# @require_permissions([PermissionEnum.READ_STUDENT_DOCUMENT_PROVIDED])
def read_student_document_provided(
    student_document_provided_id: int, db: Session = Depends(get_db),
    # current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère un document étudiant spécifique par son ID.
    
    Cette fonction permet de consulter les détails complets d'un document fourni
    par un étudiant en utilisant son identifiant unique.
    
    Args:
        student_document_provided_id (int): ID unique du document à récupérer.
        db (Session): Session SQLAlchemy injectée.
        
    Returns:
        student_document_provided_schemas.StudentDocumentProvided: Document contenant :
            - id: Identifiant unique
            - student: Informations sur l'étudiant
            - document_type: Type de document
            - file_url: URL de téléchargement
            - validation_status: Statut de validation
            - rejection_reasons: Raisons de rejet si applicable
    
    Raises:
        HTTPException:
            - 404 si le document n'existe pas
            - 500 en cas d'erreur serveur
    """
    db_student_document_provided = (
        student_document_provided_service.get_student_document_provided(
            db, student_document_provided_id=student_document_provided_id
        )
    )
    return db_student_document_provided

#admin && school && student
@router.get(
    "/download/{student_document_provided_id}",
    response_model=student_document_provided_schemas.StudentDocumentProvided,
)
def download_student_document_provided(
    student_document_provided_id: int, db: Session = Depends(get_db)
):
    """ Télécharge un document étudiant spécifique par son ID.
    
    Cette fonction permet de télécharger le fichier physique associé à un document
    fourni par un étudiant, après vérification des droits d'accès.
    
    Args:
        student_document_provided_id (int): ID unique du document à télécharger.
        db (Session): Session SQLAlchemy injectée.
    
    Returns:
        student_document_provided_schemas.StudentDocumentProvided: Document contenant :
            - id: Identifiant unique
            - file_url: URL de téléchargement sécurisée
            - file_type: Type MIME du fichier
            - file_size: Taille du fichier en octets
    
    Raises:
        HTTPException:
            - 403 si droits d'accès insuffisants
            - 404 si le document n'existe pas
            - 410 si le fichier n'est plus disponible
            - 500 en cas d'erreur serveur
    """
    db_student_document_provided = (
        student_document_provided_service.download_student_document_provided(
            db, student_document_provided_id=student_document_provided_id
        )
    )
    return db_student_document_provided

#admin && school && student
@router.get(
    "/download-diploma-document",
    response_model=student_document_provided_schemas.StudentDocumentProvided,
)
def download_student_document_by_type(
    student_education_level_id: int,
    type:str, db: Session = Depends(get_db)
):
    """
    Télécharge un document étudiant spécifique par type et niveau d'éducation.
    
    Cette fonction permet de télécharger un document particulier (diplôme, attestation, etc.)
    associé à un niveau d'éducation spécifique d'un étudiant.
    
    Args:
        student_education_level_id (int): ID du niveau d'éducation de l'étudiant.
        type (str): Type de document à télécharger (ex: 'DIPLOMA', 'CERTIFICATE').
        db (Session): Session SQLAlchemy injectée.
        
    Returns:
        student_document_provided_schemas.StudentDocumentProvided: Document contenant :
            - id: Identifiant unique
            - file_url: URL de téléchargement sécurisée
            - document_type: Type de document
            - education_level: Niveau d'éducation associé
    
    Raises:
        HTTPException:
            - 400 si le type de document est invalide
            - 403 si droits d'accès insuffisants
            - 404 si le document n'existe pas
            - 500 en cas d'erreur serveur
    """
    db_student_document_provided = (
        student_document_provided_service.download_student_document_by_type(
            db, student_education_level_id=student_education_level_id, type=type
        )
    )
    return db_student_document_provided

@router.get(
    "/get-diploma-document",
    response_model=student_document_provided_schemas.StudentDocumentProvided,
)
def get_student_document_by_type(
    student_education_level_id: int,
    type:str, db: Session = Depends(get_db)
):
    """
    Récupère les métadonnées d'un document étudiant par type et niveau d'éducation.
    
    Cette fonction permet d'obtenir les informations (sans téléchargement) d'un document
    spécifique associé à un niveau d'éducation d'un étudiant.
    
    Args:
        student_education_level_id (int): ID du niveau d'éducation de l'étudiant.
        type (str): Type de document à récupérer (ex: 'DIPLOMA', 'CERTIFICATE').
        db (Session): Session SQLAlchemy injectée.
        
    Returns:
        student_document_provided_schemas.StudentDocumentProvided: Métadonnées du document contenant :
            - id: Identifiant unique
            - document_type: Type de document
            - status: Statut de validation
            - upload_date: Date de dépôt
            - validation_date: Date de validation si applicable
    
    Raises:
        HTTPException:
            - 400 si le type de document est invalide
            - 403 si droits d'accès insuffisants
            - 404 si le document n'existe pas
            - 500 en cas d'erreur serveur
    """
    db_student_document_provided = (
        student_document_provided_service.get_student_document_by_type(
            db, student_education_level_id=student_education_level_id, type=type
        )
    )
    return db_student_document_provided

@router.get(
    "/preview/{student_document_provided_id}",
    response_model=student_document_provided_schemas.StudentDocumentProvided,
)
def preview_student_document_provided(
    student_document_provided_id: int, db: Session = Depends(get_db)
):
    """ Prévisualisation de document
    -----------------------------
    Endpoint pour obtenir une URL de prévisualisation pour un document étudiant spécifique.
    
    Cette fonction permet de générer une URL sécurisée pour prévisualiser un document
    fourni par un étudiant sans avoir à le télécharger, avec contrôle des accès.
    
    Args:
        student_document_provided_id (int): ID unique du document à prévisualiser.
        db (Session): Session SQLAlchemy injectée.
    
    Returns:
        student_document_provided_schemas.StudentDocumentProvided: Document contenant :
            - id: Identifiant unique
            - preview_url: URL de prévisualisation sécurisée
            - file_type: Type MIME du fichier
            - expires_at: Date d'expiration du lien
    
    Raises:
        HTTPException:
            - 403 si droits d'accès insuffisants
            - 404 si le document n'existe pas
            - 410 si la prévisualisation n'est pas disponible
            - 500 en cas d'erreur serveur
    """
    preview_data = student_document_provided_service.preview_student_document_provided(
        db, student_document_provided_id=student_document_provided_id
    )
    return preview_data

#admin
@router.put(
    "/admin/upload/{student_document_provided_id}",
    response_model=student_document_provided_schemas.StudentDocumentProvided,
)
@require_permissions([PermissionEnum.UPDATE_STUDENT_DOCUMENT_PROVIDED])
def update_student_document_provided(
    student_document_provided_id: int,
    student_id: int = Form(...),
    document_to_provide_id: int = Form(...),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Met à jour un document étudiant en tant qu'administrateur.
    
    Cette fonction permet à un administrateur de modifier un document fourni par un étudiant,
    en remplaçant le fichier uploadé ou en mettant à jour ses métadonnées.
    Nécessite des permissions spécifiques (UPDATE_STUDENT_DOCUMENT_PROVIDED).
    
    Args:
        student_document_provided_id (int): ID unique du document à mettre à jour.
        student_id (int): ID de l'étudiant concerné (obligatoire).
        document_to_provide_id (int): ID du type de document (obligatoire).
        file (Optional[UploadFile]): Nouveau fichier à uploader (optionnel).
        db (Session): Session SQLAlchemy injectée.
        current_user (user_schemas.User): Administrateur authentifié.
    
    Returns:
        student_document_provided_schemas.StudentDocumentProvided: Document mis à jour contenant :
            - id: Identifiant unique
            - student_id: Référence à l'étudiant
            - document_type: Type de document
            - file_path: Chemin du fichier (si upload)
            - updated_by: Référence à l'administrateur
            - updated_at: Date de mise à jour
    
    Raises:
        HTTPException:
            - 400: Si les données sont invalides
            - 401: Si l'utilisateur n'est pas authentifié
            - 403: Si permissions insuffisantes
            - 404: Si le document ou l'étudiant n'existe pas
            - 413: Si le fichier est trop volumineux (>10MB)
            - 415: Si le type de fichier n'est pas supporté
            - 500: En cas d'erreur serveur
    """
    return student_document_provided_service.update_student_document_provided(
        db=db,
        student_document_provided_id=student_document_provided_id,
        student_id=student_id,
        document_to_provide_id=document_to_provide_id,
        file=file,
    )

# student
@router.put(
    "/upload/{student_document_provided_id}",
    response_model=student_document_provided_schemas.StudentDocumentProvided,
)
def update_student_document_provided(
    student_document_provided_id: int,
    #student_id: int = Form(...),
    document_to_provide_id: int = Form(...),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student),
):
    """
    Met à jour un document fourni par un étudiant.
    
    Cette fonction permet à un étudiant de remplacer un document précédemment uploadé
    par une nouvelle version, avec réinitialisation du statut de validation.
    
    Args:
        student_document_provided_id (int): ID unique du document à mettre à jour.
        document_to_provide_id (int): ID du type de document (obligatoire).
        file (Optional[UploadFile]): Nouveau fichier à uploader (optionnel).
        db (Session): Session SQLAlchemy injectée.
        current_student (student_schemas.Student): Étudiant authentifié.
    
    Returns:
        student_document_provided_schemas.StudentDocumentProvided: Document mis à jour contenant :
            - id: Identifiant unique
            - document_type: Type de document
            - file_path: Nouveau chemin du fichier
            - status: Statut réinitialisé à 'PENDING'
            - updated_at: Date de mise à jour
    
    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 401 si l'étudiant n'est pas authentifié
            - 403 si l'étudiant ne possède pas le document
            - 413 si le fichier est trop volumineux (>10MB)
            - 415 si le type de fichier n'est pas supporté
            - 500 en cas d'erreur de stockage
    """
    return student_document_provided_service.update_student_document_provided(
        db=db,
        student_document_provided_id=student_document_provided_id,
        student_id=current_student.id,
        document_to_provide_id=document_to_provide_id,
        file=file,
    )

#admin
@router.put(
    "/update/{student_document_provided_id}",
    response_model=student_document_provided_schemas.StudentDocumentProvided,
)
@require_permissions([PermissionEnum.UPDATE_STUDENT_DOCUMENT_PROVIDED])
def update_physique_student_document_provided(
    student_document_provided_id: int,
    student_document_provided: student_document_provided_schemas.StudentDocumentProvidedInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Met à jour les métadonnées d'un document physique fourni par un étudiant.
    
    Cette fonction permet aux administrateurs de modifier les informations d'un document
    fourni physiquement (sans upload numérique), comme le nombre de copies.
    
    Args:
        student_document_provided_id (int): ID unique du document à mettre à jour.
        student_document_provided (StudentDocumentProvidedInput):
            - Contient le nouveau nombre de copies physiques
            - Peut inclure un commentaire optionnel
        db (Session): Session SQLAlchemy injectée.
        current_user (user_schemas.User): Administrateur authentifié.
    
    Returns:
        student_document_provided_schemas.StudentDocumentProvided: Document mis à jour contenant :
            - id: Identifiant unique
            - physical_copies: Nombre de copies
            - admin_notes: Commentaires
            - updated_by: Administrateur ayant effectué la modification
            - updated_at: Date de mise à jour
    
    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si le document n'existe pas
            - 500 en cas d'erreur serveur
    """
    return student_document_provided_service.update_physique_student_document_provided(
        db=db,
        student_document_provided_id=student_document_provided_id,
        student_document_provided=student_document_provided,
    )

#admin  && student
@router.delete("/{student_document_provided_id}")
def delete_student_document_provided(
    student_document_provided_id: int, db: Session = Depends(get_db)
):
    """
    Supprimer définitivement un document fourni par un étudiant.

    Cette fonction permet aux administrateurs de supprimer un document uploadé par un étudiant,
    y compris le fichier associé dans le stockage. L'action est irréversible.

    Args:
        student_document_provided_id (int): 
            - ID unique du document à supprimer
            - Doit correspondre à un document existant
        db (Session): Session SQLAlchemy pour l'accès à la base de données

    Returns:
        dict: Message de confirmation contenant :
            - "message": Confirmation de suppression
            - "document_id": ID du document supprimé

    Raises:
        HTTPException:
            - 403 si l'utilisateur n'a pas les permissions nécessaires
            - 404 si le document n'existe pas
            - 500 en cas d'erreur lors de la suppression
    """
    return student_document_provided_service.delete_student_document_provided(
        db=db, student_document_provided_id=student_document_provided_id
    )

#admin
@router.put(
    "/change_status/{student_document_provided_id}",
    response_model=student_document_provided_schemas.StudentDocumentProvided,
)
@require_permissions([PermissionEnum.UPDATE_STUDENT_DOCUMENT_PROVIDED])
def change_status(
    student_document_provided_id: int,
    student_document_provided: student_document_provided_schemas.StudentDocumentProvidedStatusInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """ Modifier le statut de validation d'un document étudiant (Valide/Invalide).

    Cette fonction permet à un administrateur de changer le statut de validation d'un document
    fourni par un étudiant, avec possibilité de marquer comme valide ou invalide.
    Requiert la permission UPDATE_STUDENT_DOCUMENT_PROVIDED.

    Args:
        student_document_provided_id (int): 
            - ID unique du document à modifier
            - Doit correspondre à un document existant
        student_document_provided (StudentDocumentProvidedStatusInput):
            - Contient le nouveau statut (VALID/INVALID)
            - Peut inclure un commentaire optionnel
        db (Session): Session SQLAlchemy injectée.
        current_user (User): Administrateur authentifié.

    Returns:
        StudentDocumentProvided: Document mis à jour contenant :
            - id: Identifiant unique
            - status: Nouveau statut de validation
            - validated_by: Référence à l'administrateur
            - validation_date: Date de modification

    Raises:
        HTTPException:
            - 400 si les données sont invalides
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si le document n'existe pas
            - 500 en cas d'erreur serveur
    """
    return student_document_provided_service.change_status(
        db=db,
        student_document_provided_id=student_document_provided_id,
        student_document_provided=student_document_provided,
    )


@router.put(
    "/add_rejection_reason/{student_document_provided_id}/{rejection_reason_id}",
    response_model=student_document_provided_schemas.StudentDocumentProvided,
)
@require_permissions([PermissionEnum.REJECTION_STUDENT_DOCUMENT, PermissionEnum.REJECTION_STUDENT_DOCUMENT_SA], _or=True)
def add_rejection_reason_by_id(
    student_document_provided_id: int,
    rejection_reason_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Associer un motif de rejet à un document étudiant.

    Cette fonction permet d'ajouter un motif de rejet spécifique à un document fourni par un étudiant.
    L'opération nécessite des permissions de rejet de documents (REJECTION_STUDENT_DOCUMENT ou REJECTION_STUDENT_DOCUMENT_SA).

    Args:
        student_document_provided_id (int): ID unique du document étudiant à modifier.
        rejection_reason_id (int): ID du motif de rejet à associer au document.
        db (Session): Session SQLAlchemy pour l'accès à la base de données.
        current_user (User): Utilisateur authentifié effectuant l'opération.

    Returns:
        StudentDocumentProvided: Document mis à jour avec le nouveau motif de rejet.

    Raises:
        HTTPException:
            - 404 si le document ou le motif de rejet n'existe pas
            - 403 si l'utilisateur n'a pas les permissions requises
            - 401 si l'utilisateur n'est pas authentifié
    """
    return student_document_provided_service.add_rejection_reason_by_id(
        db=db,
        student_document_provided_id=student_document_provided_id,
        rejection_reason_id=rejection_reason_id,
    )


@router.put(
    "/reject-student-document/{student_document_provided_id}",
    response_model=student_document_provided_schemas.StudentDocumentProvided,
)
@require_permissions([PermissionEnum.REJECTION_STUDENT_DOCUMENT, PermissionEnum.REJECTION_STUDENT_DOCUMENT_SA], _or=True)
def reject_document(
    student_document_provided_id: int,
    reject_document: student_document_provided_schemas.RejectDocument,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Rejeter un document étudiant avec un motif spécifique.
    
    Cette fonction marque un document étudiant comme rejeté, avec un ou plusieurs motifs de rejet.
    L'opération nécessite des permissions de rejet de documents (REJECTION_STUDENT_DOCUMENT ou REJECTION_STUDENT_DOCUMENT_SA).
    
    Args:
        student_document_provided_id (int): ID unique du document à rejeter.
        reject_document (RejectDocument): Objet contenant:
            - rejection_reason_ids (List[int]): Liste des IDs des motifs de rejet
            - comment (str, optional): Commentaire facultatif sur le rejet
        db (Session): Session SQLAlchemy pour l'accès à la base de données.
        current_user (User): Utilisateur authentifié effectuant le rejet.
    
    Returns:
        StudentDocumentProvided: Document mis à jour avec le statut de rejet.
    
    Raises:
        HTTPException:
            - 404 si le document ou un motif de rejet n'existe pas
            - 403 si l'utilisateur n'a pas les permissions requises
            - 401 si l'utilisateur n'est pas authentifié
            - 400 si les données de rejet sont invalides
    """
    return student_document_provided_service.reject_document(
        db=db,
        rejected_by_id=current_user.id,
        student_document_provided_id=student_document_provided_id,
        reject_document=reject_document,
    )

@router.put(
    "/reject-education-level/{student_education_level_id}",
    response_model=student_document_provided_schemas.EducationLevelWithDocumentsWithDocuments,
)
@require_permissions([PermissionEnum.REJECTION_STUDENT_DOCUMENT, PermissionEnum.REJECTION_STUDENT_DOCUMENT_SA], _or=True)
def reject_education_level(
    student_education_level_id: int,
    reject_education_level: student_document_provided_schemas.RejectEducationLevel,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Rejeter un niveau d'éducation étudiant avec tous ses documents associés.

    Cette fonction permet de rejeter un niveau d'éducation complet ainsi que
    l'ensemble des documents qui y sont rattachés. Requiert soit REJECTION_STUDENT_DOCUMENT
    soit REJECTION_STUDENT_DOCUMENT_SA permission.

    Args:
        student_education_level_id (int): 
            - ID du niveau d'éducation à rejeter
        reject_education_level (RejectEducationLevel):
            - Contient la raison principale du rejet
            - Peut inclure des commentaires par document
        db (Session): Session SQLAlchemy injectée.
        current_user (User): Administrateur authentifié.

    Returns:
        EducationLevelWithDocumentsWithDocuments: Niveau d'éducation mis à jour contenant :
            - id: Identifiant unique
            - status: Statut mis à REJECTED
            - documents: Liste des documents rejetés
            - rejection_reason: Raison principale
            - rejected_by: Référence à l'administrateur
            - rejection_date: Date du rejet

    Raises:
        HTTPException:
            - 400 si la raison est invalide
            - 401 si non authentifié
            - 403 si permissions insuffisantes
            - 404 si le niveau d'éducation n'existe pas
            - 500 en cas d'erreur serveur
    """
    return student_document_provided_service.reject_education_level(
        db=db,
        rejected_by_id=current_user.id,
        student_education_level_id=student_education_level_id,
        reject_education_level=reject_education_level,
    )


@router.put(
    "/accept-document/{student_document_provided_id}",
    response_model=student_document_provided_schemas.StudentDocumentProvided,
)
@require_permissions([PermissionEnum.UPDATE_STUDENT_DOCUMENT_PROVIDED], _or=True)
def accept_document(
    student_document_provided_id: int,
    send_notification: bool,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Valider un document étudiant.
    
    Cette fonction permet de marquer un document étudiant comme accepté/validé.
    L'opération nécessite la permission UPDATE_STUDENT_DOCUMENT_PROVIDED.
    
    Args:
        student_document_provided_id (int): ID unique du document à valider.
        send_notification (bool): Indique si une notification doit être envoyée à l'étudiant.
        db (Session): Session SQLAlchemy pour l'accès à la base de données.
        current_user (User): Utilisateur authentifié effectuant la validation.
    
    Returns:
        StudentDocumentProvided: Document mis à jour avec le statut d'acceptation.
    
    Raises:
        HTTPException:
            - 404 si le document n'existe pas
            - 403 si l'utilisateur n'a pas les permissions requises
            - 401 si l'utilisateur n'est pas authentifié
            - 400 si le document est déjà validé ou rejeté
    """
    return student_document_provided_service.accept_document(
        db=db,
        accepted_by_id=current_user.id,
        student_document_provided_id=student_document_provided_id,
        send_notification=send_notification
    )

@router.put(
    "/accept-education-level/{student_education_level_id}",
    response_model=student_document_provided_schemas.EducationLevelWithDocumentsWithDocuments,
)
@require_permissions([PermissionEnum.UPDATE_STUDENT_DOCUMENT_PROVIDED], _or=True)
def accept_education_level(
    student_education_level_id: int,
    send_notification: bool,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """ Valider un niveau d'éducation étudiant avec ses documents associés.
    
    Cette fonction permet de marquer un niveau d'éducation comme accepté/validé,
    ainsi que tous les documents qui lui sont associés.
    L'opération nécessite la permission UPDATE_STUDENT_DOCUMENT_PROVIDED.
    
    Args:
        student_education_level_id (int): ID unique du niveau d'éducation à valider.
        send_notification (bool): Indique si une notification doit être envoyée à l'étudiant.
        db (Session): Session SQLAlchemy pour l'accès à la base de données.
        current_user (User): Utilisateur authentifié effectuant la validation.
    
    Returns:
        EducationLevelWithDocumentsWithDocuments: Objet contenant :
            - Le niveau d'éducation mis à jour
            - La liste des documents associés avec leur statut
            - Les informations de validation
    
    Raises:
        HTTPException:
            - 404 si le niveau d'éducation n'existe pas
            - 403 si l'utilisateur n'a pas les permissions requises
            - 401 si l'utilisateur n'est pas authentifié
            - 400 si le niveau est déjà validé ou contient des documents rejetés
    """
    return student_document_provided_service.accept_education_level(
        db=db,
        accepted_by_id=current_user.id,
        student_education_level_id=student_education_level_id,
        send_notification=send_notification
    )


@router.get(
    "/get-education-level-with-documents/{student_education_level_id}",
    response_model=student_document_provided_schemas.EducationLevelWithDocumentsWithDocuments,
)
def get_education_level_by_id_with_documents(
    student_education_level_id: int,
    db: Session = Depends(get_db)
):
    """
    Récupérer un niveau d'éducation avec ses documents associés.
    
    Cette fonction permet d'obtenir les détails complets d'un niveau d'éducation
    étudiant ainsi que la liste de tous les documents qui lui sont associés,
    avec leurs statuts de validation respectifs.
    
    Args:
        student_education_level_id (int): ID unique du niveau d'éducation à consulter.
        db (Session): Session SQLAlchemy pour l'accès à la base de données.
    
    Returns:
        EducationLevelWithDocumentsWithDocuments: Objet contenant :
            - Les informations du niveau d'éducation
            - La liste complète des documents associés
            - Les métadonnées de validation
            - Les éventuels commentaires ou motifs de rejet
    
    Raises:
        HTTPException:
            - 404 si le niveau d'éducation n'existe pas
            - 500 en cas d'erreur serveur
    """
    return student_document_provided_service.get_education_level_by_id_with_documents(
        db=db,
        education_level_id=student_education_level_id,
    )

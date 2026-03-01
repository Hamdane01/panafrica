from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    BackgroundTasks,
    File,
    UploadFile,
    Query,
)
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from app.decorators.v1.permissions import require_permissions
from app.services.v1 import student_service
from app.utils.database import get_db
from app.schemas.v1 import student as student_schemas
from app.schemas.v1 import user as user_schemas
from typing import Optional
from app.utils.auth import get_current_user, get_current_student
from app.utils.enums.permissions_enum import PermissionEnum




# Password hashing context using bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

router = APIRouter(prefix="/students")

#admin
@router.post("/create", response_model=student_schemas.Student)
@require_permissions([PermissionEnum.CREATE_STUDENT])
def create_student(
    student: student_schemas.StudentCreate, db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(
        get_current_user
    ),
    
):
    """
    Créer un nouveau profil étudiant.

    Cet endpoint permet aux administrateurs de créer un nouveau profil étudiant.
    Nécessite la permission CREATE_STUDENT.

    Args:
        student (StudentCreate): 
            Objet contenant:
            - first_name (str): Prénom de l'étudiant
            - last_name (str): Nom de famille
            - email (str): Email valide et unique
            - phone (str): Numéro de téléphone
            - gender (str): Genre (M/F/O)
            - birth_date (Optional[date]): Date de naissance
            - nationality_id (Optional[int]): ID nationalité
            - country_id (Optional[int]): ID pays
        db (Session): 
            Session de base de données
        current_user (User): 
            Administrateur authentifié

    Returns:
        Student: 
            Profil créé contenant:
            - id (int): ID unique
            - Toutes les informations fournies
            - created_at (datetime): Date de création
            - created_by (int): ID de l'administrateur créateur

    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 409: Email déjà utilisé
            - 422: Erreur de validation
            - 500: Erreur serveur interne
    """
    # Hash the student's password
    student.password = pwd_context.hash(student.password)

    return student_service.create_student(db=db, student=student)

#school admin
@router.get("/", response_model=list[student_schemas.Student])
@require_permissions([PermissionEnum.READ_STUDENT_SA, PermissionEnum.READ_STUDENT], _or=True)
def read_students(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
     current_user: user_schemas.User = Depends(
        get_current_user
    ),
    
):
    """
    Récupérer la liste des étudiants (admin école).

    Cet endpoint permet aux administrateurs d'école de lister tous les étudiants
    avec pagination. Nécessite READ_STUDENT_SA ou READ_STUDENT.

    Args:
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): 
            Nombre maximum d'enregistrements à retourner
        db (Session): 
            Session de base de données
        current_user (User): 
            Administrateur authentifié

    Returns:
        List[Student]: 
            Liste des étudiants contenant pour chacun:
            - id (int): ID unique
            - first_name (str): Prénom
            - last_name (str): Nom
            - email (str): Email
            - phone (str): Téléphone
            - status (str): Statut (active/inactive)
            - created_at (datetime): Date de création

    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 500: Erreur serveur interne
    """
    students = student_service.get_students(db, skip=skip, limit=limit)
    return students


#school admin
@router.get("/active_students", response_model=list[student_schemas.Student])
@require_permissions([
    PermissionEnum.READ_STUDENT_SA, 
    PermissionEnum.READ_STUDENT, 
    PermissionEnum.READ_STUDENT_SO, 
    PermissionEnum.READ_STUDENT_E, 
    PermissionEnum.READ_STUDENT_M, 
    PermissionEnum.READ_PAYMENT,
    PermissionEnum.READ_STUDENT_CERTIFICATE, 
    PermissionEnum.READ_STUDENT_CERTIFICATE_SA
], _or=True)
def read_active_students(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(
        get_current_user
    ),
):
    """
    Récupérer la liste des étudiants actifs.

    Cet endpoint retourne tous les étudiants ayant un statut actif
    avec pagination. Nécessite une des permissions READ_STUDENT_*.

    Args:
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): 
            Nombre maximum d'enregistrements à retourner
        db (Session): 
            Session de base de données
        current_user (User): 
            Administrateur authentifié

    Returns:
        List[Student]: 
            Liste des étudiants actifs contenant:
            - Toutes les informations de base
            - status: "active"
            - last_activity (Optional[datetime]): Dernière activité
            - enrollment_count (int): Nombre d'inscriptions

    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 500: Erreur serveur interne
    """
    students = student_service.get_active_students(db, skip=skip, limit=limit, current_user=current_user)
    return students


#school admin
@router.get("/disable_students", response_model=list[student_schemas.Student])
@require_permissions([PermissionEnum.READ_STUDENT_SA, PermissionEnum.READ_STUDENT], _or=True)
def read_disable_students(
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(
        get_current_user
    ),
    
):
    """
    Récupérer la liste des étudiants désactivés.

    Cet endpoint permet aux administrateurs de lister les étudiants
    ayant un statut inactif/désactivé. Nécessite READ_STUDENT_SA ou READ_STUDENT.

    Args:
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): 
            Nombre maximum d'enregistrements à retourner
        db (Session): 
            Session de base de données
        current_user (User): 
            Administrateur authentifié

    Returns:
        List[Student]: 
            Liste des étudiants désactivés contenant:
            - Toutes les informations de base
            - status: "inactive"
            - disabled_at (datetime): Date de désactivation
            - disabled_by (int): ID de l'administrateur
            - disable_reason (Optional[str]): Raison

    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 500: Erreur serveur interne
    """
    students = student_service.get_disable_students(db, skip=skip, limit=limit, current_user=current_user)
    return students


#school admin
@router.post("/search", response_model=list[student_schemas.Student])
@require_permissions([PermissionEnum.READ_STUDENT_SA, PermissionEnum.READ_STUDENT], _or=True)
def search_students(
    search_student: student_schemas.SearchStudentsInput,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(
        get_current_user
    ),
):
    """
    Rechercher et filtrer des étudiants selon des critères avancés.

    Cet endpoint permet aux administrateurs de rechercher des étudiants
    avec des filtres complexes et une pagination. Nécessite READ_STUDENT_SA ou READ_STUDENT.

    Args:
        search_student (SearchStudentsInput): 
            Objet contenant les critères de recherche:
            - search (Optional[str]): Terme de recherche général
            - gender (Optional[str]): Genre (M/F/O)
            - country_id (Optional[int]): ID du pays
            - nationality_id (Optional[int]): ID de la nationalité
            - city_id (Optional[int]): ID de la ville
            - created_by_id (Optional[int]): ID du créateur
            - status (Optional[str]): Statut (active/inactive)
            - created_at_range (Optional[Tuple[datetime, datetime]]): Période de création
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter
        limit (Optional[int]): 
            Nombre maximum d'enregistrements
        db (Session): 
            Session de base de données
        current_user (User): 
            Administrateur authentifié

    Returns:
        List[Student]: 
            Liste des étudiants correspondants avec:
            - Toutes les informations de base
            - score (float): Pertinence dans la recherche

    Raises:
        HTTPException:
            - 400: Paramètres de recherche invalides
            - 403: Permissions insuffisantes
            - 500: Erreur serveur interne
    """
    students = student_service.search_students(
        db, search_student=search_student, skip=skip, limit=limit,current_user=current_user
    )
    return students


#open
@router.get("/get_by_email", response_model=student_schemas.Student)
def read_student(
    email: str, db: 
    Session = Depends(get_db)
):
    """
    Récupérer un étudiant par son adresse email.

    Cet endpoint permet de retrouver un étudiant spécifique
    en utilisant son adresse email unique.

    Args:
        email (str): 
            Adresse email de l'étudiant (format valide requis)
        db (Session): 
            Session de base de données

    Returns:
        Student: 
            Profil étudiant contenant:
            - id (int): ID unique
            - first_name (str): Prénom
            - last_name (str): Nom
            - email (str): Email (identique à la recherche)
            - phone (str): Téléphone
            - status (str): Statut (active/inactive)

    Raises:
        HTTPException:
            - 400: Email invalide
            - 404: Étudiant non trouvé
            - 500: Erreur serveur interne
    """
    db_student = student_service.get_student_by_email(db, email=email)
    return db_student


#admin school
@router.get("/{student_id}", response_model=student_schemas.Student)
@require_permissions([PermissionEnum.READ_STUDENT_SA, PermissionEnum.READ_STUDENT,PermissionEnum.READ_STUDENT_SO,PermissionEnum.READ_STUDENT_M,PermissionEnum.READ_STUDENT_E], _or=True)
def read_student(
    student_id: int, 
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),  
):
    """
    Récupérer un étudiant spécifique par son ID.

    Cet endpoint permet d'obtenir les détails complets d'un étudiant
    en utilisant son identifiant unique. Nécessite une permission READ_STUDENT_*.

    Args:
        student_id (int): 
            ID de l'étudiant (>0)
        db (Session): 
            Session de base de données
        current_user (User): 
            Administrateur authentifié

    Returns:
        Student: 
            Objet contenant:
            - Toutes les informations de base
            - education_levels (List[StudentEducationLevel]): Parcours académique
            - enrollments (List[Enrollment]): Inscriptions
            - documents (List[StudentDocument]): Documents fournis
            - last_activity (datetime): Dernière connexion

    Raises:
        HTTPException:
            - 403: Permissions insuffisantes
            - 404: Étudiant non trouvé
            - 500: Erreur serveur interne
    """
    db_student = student_service.get_student(db, student_id=student_id)
    return db_student


#admin student
@router.put("/{student_id}", response_model=student_schemas.Student)
def update_student(
    student_id: int,
    student: student_schemas.StudentInput,
    db: Session = Depends(get_db),
):
    """
    Mettre à jour les informations d'un étudiant.

    Cet endpoint permet de modifier les données personnelles
    d'un étudiant existant. L'email ne peut pas être modifié.

    Args:
        student_id (int): 
            ID de l'étudiant à modifier (>0)
        student (StudentInput): 
            Objet contenant les champs modifiables:
            - first_name (str): Prénom
            - last_name (str): Nom
            - phone (str): Téléphone
            - gender (str): Genre
            - date_of_birth (date): Date de naissance
            - birth_place (str): Lieu de naissance
            - identity_number (str): Numéro d'identité
            - expiry_date (date): Date d'expiration
            - postal_code (str): Code postal
            - image (UploadFile): Photo
            - city_id (int): ID ville
            - nationality_id (int): ID nationalité
        db (Session): 
            Session de base de données

    Returns:
        Student: 
            Étudiant mis à jour avec:
            - Toutes les nouvelles valeurs
            - updated_at (datetime): Date de modification

    Raises:
        HTTPException:
            - 400: Données invalides
            - 403: Non autorisé
            - 404: Étudiant non trouvé
            - 422: Erreur de validation
            - 500: Erreur serveur interne
    """
    return student_service.update_student(
        db=db, student_id=student_id, student=student
    )


#student
@router.put("/change_password/{student_id}", response_model=student_schemas.Student)
def change_student_password(
    student_id: int,
    student: student_schemas.StudentPasswordInput,
    db: Session = Depends(get_db),
):
    """
    Modifier le mot de passe d'un étudiant.

    Cet endpoint permet à un étudiant de changer son mot de passe
    après vérification de l'ancien mot de passe.

    Args:
        student_id (int): 
            ID de l'étudiant (>0)
        student (StudentPasswordInput): 
            Objet contenant:
            - old_password (str): Mot de passe actuel (hashé)
            - new_password (str): Nouveau mot de passe (doit respecter les règles de sécurité)
        db (Session): 
            Session de base de données

    Returns:
        Student: 
            Étudiant avec:
            - password_changed_at (datetime): Date du changement
            - Autres informations inchangées

    Raises:
        HTTPException:
            - 400: Mot de passe invalide ou règles non respectées
            - 401: Ancien mot de passe incorrect
            - 403: Tentative sur un autre étudiant
            - 404: Étudiant non trouvé
            - 500: Erreur serveur interne
    """
    return student_service.change_student_password(
        db=db, student_id=student_id, student=student
    )


#admin
@router.delete("/{student_id}")
@require_permissions([PermissionEnum.DELETE_STUDENT_SA, PermissionEnum.DELETE_STUDENT], _or=True)
def delete_student(
    student_id: int, 
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),  
):
    """
    Supprimer définitivement un étudiant.

    Cet endpoint permet aux administrateurs de supprimer un profil étudiant
    et toutes ses données associées. Nécessite DELETE_STUDENT_SA ou DELETE_STUDENT.

    Args:
        student_id (int): 
            ID de l'étudiant à supprimer (>0)
        db (Session): 
            Session de base de données
        current_user (User): 
            Administrateur authentifié

    Returns:
        dict: 
            Message de confirmation contenant:
            - message (str): "Étudiant supprimé avec succès"
            - student_id (int): ID de l'étudiant supprimé
            - deleted_at (datetime): Date de suppression
            - deleted_by (int): ID de l'administrateur

    Raises:
        HTTPException:
            - 403: Permissions insuffisantes
            - 404: Étudiant non trouvé
            - 500: Erreur serveur interne
    """
    return student_service.delete_student(db=db, student_id=student_id)


#admin
@router.get("/activate/{student_id}", response_model=student_schemas.Student)
@require_permissions([PermissionEnum.UPDATE_STUDENT])
def activate_student(
    student_id: int, 
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),  
):
    """
    Activer un étudiant désactivé.

    Cet endpoint permet de réactiver le compte d'un étudiant
    précédemment désactivé. Nécessite UPDATE_STUDENT.

    Args:
        student_id (int): 
            ID de l'étudiant à activer (>0)
        db (Session): 
            Session de base de données
        current_user (User): 
            Administrateur authentifié

    Returns:
        Student: 
            Étudiant activé avec:
            - status: "active"
            - activated_at (datetime): Date d'activation
            - activated_by (int): ID de l'administrateur

    Raises:
        HTTPException:
            - 400: Étudiant déjà actif
            - 403: Permissions insuffisantes
            - 404: Étudiant non trouvé
            - 500: Erreur serveur interne
    """
    return student_service.activate_student(db=db, student_id=student_id)


#admin
@router.get("/disactivate/{student_id}", response_model=student_schemas.Student)
@require_permissions([PermissionEnum.UPDATE_STUDENT])
def disactivate_student(
    student_id: int, 
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),  
):
    """
    Désactiver un étudiant.

    Cet endpoint permet de désactiver un compte étudiant
    (soft delete). Nécessite UPDATE_STUDENT.

    Args:
        student_id (int): 
            ID de l'étudiant à désactiver (>0)
        db (Session): 
            Session de base de données
        current_user (User): 
            Administrateur authentifié

    Returns:
        Student: 
            Étudiant désactivé avec:
            - status: "inactive"
            - disactivated_at (datetime): Date de désactivation
            - disactivated_by (int): ID de l'administrateur
            - disactivate_reason (Optional[str]): Raison

    Raises:
        HTTPException:
            - 400: Étudiant déjà désactivé
            - 403: Permissions insuffisantes
            - 404: Étudiant non trouvé
            - 500: Erreur serveur interne
    """
    return student_service.disactivate_student(db=db, student_id=student_id)


#student
@router.post("/upload_profile/{student_id}", response_model=student_schemas.Student)
def upload_profile(
    student_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)
):
    """
    Mettre à jour la photo de profil d'un étudiant.

    Cet endpoint permet de changer la photo de profil d'un étudiant.
    L'image est redimensionnée et stockée de manière sécurisée.

    Args:
        student_id (int): 
            ID de l'étudiant (>0)
        file (UploadFile): 
            Fichier image (JPEG/PNG, max 5MB)
        db (Session): 
            Session de base de données

    Returns:
        Student: 
            Étudiant mis à jour avec:
            - profile_picture_url (str): URL de la nouvelle image
            - profile_picture_thumb_url (str): URL de la miniature

    Raises:
        HTTPException:
            - 400: Fichier invalide ou trop volumineux
            - 403: Non autorisé
            - 404: Étudiant non trouvé
            - 415: Type d'image non supporté
            - 500: Erreur de traitement
    """
    return student_service.upload_profile(db=db, student_id=student_id, file=file)


#oepn
@router.get("/profile_picture/{file_name}", response_model=student_schemas.Student)
def get_profile_picture(file_name: str, db: Session = Depends(get_db)):
    """
    Récupérer la photo de profil d'un étudiant.

    Cet endpoint sert directement le fichier image de profil
    ou sa miniature si disponible.

    Args:
        file_name (str): 
            Nom du fichier avec extension
            (format: 'student_[ID]_[hash].[ext]')
        db (Session): 
            Session de base de données

    Returns:
        FileResponse: 
            Contenu binaire de l'image avec:
            - Content-Type: image/jpeg ou image/png
            - Headers de cache

    Raises:
        HTTPException:
            - 404: Fichier non trouvé
            - 410: Fichier supprimé
            - 500: Erreur de lecture
    """
    return student_service.get_profile_picture(db=db, file_name=file_name)


@router.post(
    "/upload-payment-receipt/{student_id}",
    response_model=student_schemas.Student,
    summary="Upload a student's payment receipt",
    description="""
    Upload a scanned or digital copy of a payment receipt for a specific student.

    - The `student_id` is required and must reference an existing student.
    - The uploaded file will be saved and linked to the student's profile.
    """,
)
def upload_payment_receipt(
    student_id: int,
    payment_receipt: UploadFile= File(..., description="The payment receipt file to upload (PDF, PNG, JPEG, etc.)"),
    db: Session = Depends(get_db),
):
    """
    Uploader un reçu de paiement pour un étudiant.

    Cet endpoint permet d'associer un justificatif de paiement
    (reçu, quittance) au profil d'un étudiant.

    Args:
        student_id (int): 
            ID de l'étudiant (>0)
        payment_receipt (UploadFile): 
            Fichier du reçu (PDF/PNG/JPEG, max 10MB)
        db (Session): 
            Session de base de données

    Returns:
        Student: 
            Étudiant mis à jour avec:
            - payment_receipt_url (str): URL du reçu
            - payment_verified (bool): État de vérification
            - payment_date (datetime): Date d'upload

    Raises:
        HTTPException:
            - 400: Fichier invalide ou trop volumineux
            - 403: Non autorisé
            - 404: Étudiant non trouvé
            - 415: Type de fichier non supporté
            - 500: Erreur de stockage
    """
    return student_service.upload_payment_receipt(db=db, student_id=student_id, payment_receipt=payment_receipt)


@router.get("/payment_receipt/{file_name}", response_model=student_schemas.Student)
def get_payment_receipt(file_name: str, db: Session = Depends(get_db)):
    """
    Récupérer l'étudiant associé à un reçu de paiement.

    Cet endpoint permet de retrouver le profil étudiant
    à partir du nom de fichier d'un reçu de paiement.

    Args:
        file_name (str): 
            Nom du fichier reçu (format: 'receipt_[hash].[ext]')
        db (Session): 
            Session de base de données

    Returns:
        Student: 
            Profil étudiant contenant:
            - Toutes les informations de base
            - payment_receipt_url (str): URL du reçu
            - payment_details (Optional[dict]): Détails du paiement

    Raises:
        HTTPException:
            - 404: Reçu ou étudiant non trouvé
            - 500: Erreur de recherche
    """
    return student_service.get_payment_receipt(db=db, file_name=file_name)

@router.post(
    "/registered",
    response_model=list[student_schemas.Student],
    summary="Search Registered Students",
    description="""
    Retrieve a list of registered students based on search filters.

    Accessible to users with either `READ_REGISTRERED_STUDENT_SA` or `READ_REGISTRERED_STUDENT` permission.
    
    Supports pagination with `skip` and `limit`.
    """,
)
@require_permissions(
    [PermissionEnum.READ_REGISTRERED_STUDENT_SA, PermissionEnum.READ_REGISTRERED_STUDENT],
    _or=True
)
def read_registered_students(
    search_student: student_schemas.SearchStudentsInput,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(None, description="Maximum number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Rechercher des étudiants inscrits avec filtres avancés.

    Cet endpoint permet de lister les étudiants inscrits
    avec des critères de recherche complexes. Nécessite
    READ_REGISTRERED_STUDENT_SA ou READ_REGISTRERED_STUDENT.

    Args:
        search_student (SearchStudentsInput): 
            Objet contenant les filtres:
            - search (Optional[str]): Terme général
            - registration_status (str): Statut d'inscription
            - payment_verified (bool): Paiement vérifié
            - session_id (int): ID de la session
            - sort_by (str): Champ de tri
            - order (str): Ordre (asc/desc)
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter
        limit (Optional[int]): 
            Nombre maximum d'enregistrements
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        List[Student]: 
            Liste des étudiants inscrits avec:
            - Toutes les informations de base
            - registration_details (dict): Détails d'inscription
            - payment_status (str): Statut paiement

    Raises:
        HTTPException:
            - 400: Paramètres invalides
            - 403: Permissions insuffisantes
            - 500: Erreur de recherche
    """
    students = student_service.search_registered_students(
        db, search_student=search_student, skip=skip, limit=limit, current_user=current_user
    )
    return students


@router.get(
    "/download-receipt/{student_session_id}",
    summary="Download Student Payment Receipt",
    description="""
    Download the payment receipt associated with a registered student.

    Requires one of the following permissions:
    - `READ_REGISTRERED_STUDENT_SA`
    - `READ_REGISTRERED_STUDENT`

    The receipt is fetched using the `student_session_id` provided in the path.
    """
)
@require_permissions(
    [PermissionEnum.READ_REGISTRERED_STUDENT_SA, PermissionEnum.READ_REGISTRERED_STUDENT],
    _or=True
)
def download_student_payment_receipt(
    student_session_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Télécharger un reçu de paiement pour une session étudiante.

    Cet endpoint permet de récupérer le justificatif de paiement
    d'un étudiant pour une session spécifique. Nécessite
    READ_REGISTRERED_STUDENT_SA ou READ_REGISTRERED_STUDENT.

    Args:
        student_session_id (int): 
            ID de la session étudiante (>0)
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        FileResponse: 
            Fichier du reçu avec:
            - Content-Type: selon le type de fichier
            - Content-Disposition: attachment
            - Headers de cache

    Raises:
        HTTPException:
            - 403: Permissions insuffisantes
            - 404: Reçu non trouvé
            - 410: Reçu supprimé
            - 500: Erreur de lecture
    """
    return student_service.download_student_payment_receipt(
        db, student_session_id=student_session_id
    )

from fastapi import APIRouter, Depends, File, Form, UploadFile, Query,HTTPException
from pydantic import ValidationError
from sqlalchemy.orm import Session
from app.decorators.v1.permissions import require_permissions
from app.services.v1 import student_education_level_service,student_document_provided_service,student_service
from app.utils.database import get_db
from app.schemas.v1 import student_education_level as student_education_level_schemas, student_document_provided as student_document_provided_schemas
from typing import Optional
from app.schemas.v1 import student as student_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.auth import get_current_student, get_current_user
import json
from app.utils.enums.permissions_enum import PermissionEnum


router = APIRouter(prefix="/student_education_levels")

#student
@router.post("/", response_model=student_education_level_schemas.StudentEducationLevel)
def create_student_education_level(
    student_education_level: student_education_level_schemas.StudentEducationLevelInput,
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student),
):
    """
    Créer un nouveau niveau d'éducation pour un étudiant.

    Cette endpoint permet à un étudiant authentifié d'enregistrer un nouveau niveau d'éducation 
    dans son parcours académique (diplôme, année d'étude, etc.).

    Args:
        student_education_level (StudentEducationLevelInput): 
            Données du niveau d'éducation contenant:
            - name (str): Nom du niveau d'éducation
            - education_level_id (int): ID du niveau d'éducation
            - domain_id (int): ID du domaine d'étude
            - country_id (int): ID du pays
            - city_id (int): ID de la ville
            - school (str): Nom de l'établissement
            - specialization (str): Spécialisation
            - is_current (bool): Si c'est le niveau actuel
            - mention (str): Mention obtenue
            - mark (float): Note obtenue
            - total_marks (float): Note maximale possible
            - graduation_year (int): Année d'obtention
        db (Session): Session de base de données SQLAlchemy
        current_student (Student): Étudiant authentifié

    Returns:
        StudentEducationLevel: Le niveau d'éducation créé avec tous ses détails

    Raises:
        HTTPException:
            - 400: Si les données sont invalides
            - 401: Si l'étudiant n'est pas authentifié
            - 422: Si la validation des données échoue
    """
    return student_education_level_service.create_student_education_level(
        db=db,
        student_education_level=student_education_level,
        current_student=current_student,
    )

#student
@router.post("/create", response_model=student_education_level_schemas.StudentEducationLevel)
def create_student_education_level(
    studentEducationLevel: str = Form(...),  # Get the student education level data as a JSON string from the form data
    diploma_file: Optional[UploadFile] = File(None),  # Optionally get the diploma file from the form data
    grade_report_file: Optional[UploadFile] = File(None),  # Optionally get the grade report file from the form data
    db: Session = Depends(get_db),  # Database session dependency
    current_student: student_schemas.Student = Depends(get_current_student),  # Current authenticated student
):
    """
    Créer un niveau d'éducation étudiant avec fichiers joints.

    Cette endpoint permet de créer un nouveau niveau d'éducation avec la possibilité
    d'uploader des fichiers justificatifs (diplôme, relevé de notes).
    Les données principales sont transmises sous forme de JSON string dans le FormData.

    Args:
        studentEducationLevel (str): 
            Chaîne JSON représentant les données StudentEducationLevelInput:
            - name (str): Nom du niveau
            - education_level_id (int): ID du niveau
            - domain_id (int): ID du domaine
            - country_id (int): ID du pays
            - city_id (int): ID de la ville
            - school (str): Nom de l'établissement
            - specialization (str): Spécialisation
            - is_current (bool): Niveau actuel
            - mention (str): Mention obtenue
            - mark (float): Note
            - total_marks (float): Note maximale
            - graduation_year (int): Année d'obtention
        diploma_file (Optional[UploadFile]): 
            Fichier du diplôme (PDF, image)
        grade_report_file (Optional[UploadFile]): 
            Fichier du relevé de notes (PDF, image)
        db (Session): Session de base de données
        current_student (Student): Étudiant authentifié

    Returns:
        StudentEducationLevel: Le niveau d'éducation créé avec ses documents

    Raises:
        HTTPException:
            - 400: Erreur de traitement
            - 401: Non authentifié
            - 422: Validation des données échouée
    """
    try:
        # Parse the studentEducationLevel string into a Python object (JSON to dict)
        student_education_level_obj = student_education_level_schemas.StudentEducationLevelInput(**json.loads(studentEducationLevel))
        
        # Create a new student education level record in the database
        student_education_level_created = student_education_level_service.create_student_education_level(
            db=db,
            student_education_level=student_education_level_obj,
            current_student=current_student,
        )
        
        # If a diploma file is provided, upload it to the student's record
        if diploma_file:
            diploma_document = student_education_level_service.get_or_create_document_type(
                db=db, 
                short_name='diploma', 
                name='Diplome'
            )
            if diploma_document:
                student_document_provided_service.upload_student_document_provided(
                    db=db,
                    student_id=current_student.id,
                    document_to_provide_id=diploma_document.id,
                    student_education_level_id=student_education_level_created.id,
                    file=diploma_file,
                )
        
        # If a grade report file is provided, upload it to the student's record
        if grade_report_file:
            grade_report_document = student_education_level_service.get_or_create_document_type(
                db=db, 
                short_name='grade_report', 
                name="Relevee de notes"
            )
            if grade_report_document:
                student_document_provided_service.upload_student_document_provided(
                    db=db,
                    student_id=current_student.id,
                    document_to_provide_id=grade_report_document.id,
                    student_education_level_id=student_education_level_created.id,
                    file=grade_report_file,
                )
        
        return student_education_level_created  # Return the created student education level
    except ValidationError as e:
        raise HTTPException(
            status_code=422,
            detail=e.errors()
        )
    except HTTPException as e:
        raise e  # If an HTTPException is raised, re-raise it
        
    except Exception as e:
        # Rollback the transaction in case of an unexpected error
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTPException with error details

@router.post("/admin/create", response_model=student_education_level_schemas.StudentEducationLevel)
@require_permissions([PermissionEnum.CREATE_STUDENT_EDUCATION_LEVEL])
def create_student_education_level(
    studentEducationLevel: str = Form(...),  # Get the student education level data as a JSON string from the form data
    diploma_file: Optional[UploadFile] = File(None),  # Optionally get the diploma file from the form data
    grade_report_file: Optional[UploadFile] = File(None),  # Optionally get the grade report file from the form data
    db: Session = Depends(get_db),  # Database session dependency
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Créer un niveau d'éducation étudiant en tant qu'administrateur.

    Version administrateur pour créer un niveau d'éducation pour n'importe quel étudiant,
    avec gestion des fichiers joints (diplôme, relevé de notes).
    Nécessite les permissions CREATE_STUDENT_EDUCATION_LEVEL.

    Args:
        studentEducationLevel (str): 
            Chaîne JSON représentant StudentEducationLevelByAdminInput:
            - student_id (int): ID de l'étudiant concerné
            - name (str): Nom du niveau
            - education_level_id (int): ID du niveau
            - domain_id (int): ID du domaine
            - country_id (int): ID du pays
            - city_id (int): ID de la ville
            - school (str): Établissement
            - specialization (str): Spécialisation
            - is_current (bool): Niveau actuel
            - mention (str): Mention
            - mark (float): Note
            - total_marks (float): Note maximale
            - graduation_year (int): Année d'obtention
        diploma_file (Optional[UploadFile]): Fichier du diplôme
        grade_report_file (Optional[UploadFile]): Fichier du relevé de notes
        db (Session): Session de base de données
        current_user (User): Administrateur authentifié

    Returns:
        StudentEducationLevel: Le niveau d'éducation créé avec documents

    Raises:
        HTTPException:
            - 400: Erreur de traitement
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 404: Étudiant non trouvé
            - 422: Validation des données échouée
    """
    try:
        # Parse the studentEducationLevel string into a Python object (JSON to dict)
        student_education_level_obj = student_education_level_schemas.StudentEducationLevelByAdminInput(**json.loads(studentEducationLevel))
        
        student = student_service.get_student(db=db, student_id=student_education_level_obj.student_id)
        if not student:
            raise HTTPException(status_code=404, detail="No valid Student found")

        
        # Create a new student education level record in the database
        student_education_level_created = student_education_level_service.create_student_education_level(
            db=db,
            student_education_level=student_education_level_obj,
            current_student=student,
        )
        
        # If a diploma file is provided, upload it to the student's record
        if diploma_file:
            diploma_document = student_education_level_service.get_or_create_document_type(
                db=db, 
                short_name='diploma', 
                name="Diplome"
            )
            if diploma_document:
                student_document_provided_service.upload_student_document_provided(
                    db=db,
                    student_id=student_education_level_obj.student_id,
                    document_to_provide_id=diploma_document.id,
                    student_education_level_id=student_education_level_created.id,
                    file=diploma_file,
                )
        
        # If a grade report file is provided, upload it to the student's record
        if grade_report_file:
            grade_report_document = student_education_level_service.get_or_create_document_type(
                db=db, 
                short_name='grade_report', 
                name="Relevee de note"
            )
            if grade_report_document:
                student_document_provided_service.upload_student_document_provided(
                    db=db,
                    student_id=student_education_level_obj.student_id,
                    document_to_provide_id=grade_report_document.id,
                    student_education_level_id=student_education_level_created.id,
                    file=grade_report_file,
                )
        
        return student_education_level_created  # Return the created student education level
    except ValidationError as e:
        raise HTTPException(
            status_code=422,
            detail=e.errors()
        )
    except HTTPException as e:
        raise e  # If an HTTPException is raised, re-raise it
        
    except Exception as e:
        # Rollback the transaction in case of an unexpected error
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTPException with error details
    
    
#student
@router.get(
    "/",
    response_model=list[student_document_provided_schemas.EducationLevelWithDocumentsWithDocuments],
)
def read_student_education_levels(
    search: Optional[str] = "",
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_student: student_schemas.Student = Depends(get_current_student),
):
    """
    Récupérer les niveaux d'éducation d'un étudiant avec leurs documents.

    Cet endpoint permet à un étudiant authentifié de récupérer la liste de tous ses
    niveaux d'éducation enregistrés, avec les documents associés (diplômes, relevés).
    Supporte la pagination et la recherche.

    Args:
        search (Optional[str]): Terme de recherche pour filtrer les résultats
        skip (Optional[int]): Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): Nombre maximum d'enregistrements à retourner
        db (Session): Session de base de données SQLAlchemy
        current_student (Student): Étudiant authentifié

    Returns:
        List[EducationLevelWithDocumentsWithDocuments]: 
            Liste des niveaux d'éducation avec:
            - Détails du niveau (nom, établissement, etc.)
            - Documents associés (diplômes, relevés)

    Raises:
        HTTPException:
            - 401: Si l'étudiant n'est pas authentifié
    """
    result = (
        student_education_level_service.get_student_education_levels(
            db, search=search, skip=skip, limit=limit, current_student=current_student
        )
    )
    return result


#admin
@router.get(
    "/student",
    response_model=list[student_education_level_schemas.StudentEducationLevel],
)
#@require_permissions([PermissionEnum.READ_STUDENT_EDUCATION_LEVEL])
def read_student_education_levels(
    student_id: int,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    #current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Récupérer les niveaux d'éducation d'un étudiant spécifique (admin).

    Version administrateur pour obtenir les niveaux d'éducation d'un étudiant
    identifié par son ID. Nécessitera normalement la permission READ_STUDENT_EDUCATION_LEVEL.

    Args:
        student_id (int): ID de l'étudiant concerné
        skip (Optional[int]): Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): Nombre maximum d'enregistrements à retourner
        db (Session): Session de base de données SQLAlchemy

    Returns:
        List[StudentEducationLevel]: 
            Liste des niveaux d'éducation de l'étudiant

    Raises:
        HTTPException:
            - 404: Si l'étudiant n'existe pas
            - (Futur) 403: Si permissions insuffisantes
    """
    student_education_levels = (
        student_education_level_service.get_student_education_levels_by_student(
            db, student_id=student_id, skip=skip, limit=limit
        )
    )
    return student_education_levels

#admin 
@router.get(
    "/all",
    response_model=list[student_document_provided_schemas.EducationLevelWithDocumentsWithDocuments],
)
@require_permissions([PermissionEnum.READ_STUDENT_EDUCATION_LEVEL])
async def read_student_education_levels(
    search: Optional[str] = "",
    skip: Optional[int] = Query(0, ge=0),
    limit: Optional[int] = Query(100, ge=1),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupérer tous les niveaux d'éducation du système (admin complet).

    Endpoint administrateur pour obtenir la liste complète de tous les niveaux d'éducation
    enregistrés dans le système, avec pagination et recherche.
    Nécessite la permission READ_STUDENT_EDUCATION_LEVEL.

    Args:
        search (Optional[str]): Terme de recherche pour filtrer les résultats
        skip (Optional[int]): Nombre d'enregistrements à sauter (min=0)
        limit (Optional[int]): Nombre maximum d'enregistrements (min=1)
        db (Session): Session de base de données SQLAlchemy
        current_user (User): Administrateur authentifié

    Returns:
        List[EducationLevelWithDocumentsWithDocuments]: 
            Liste complète des niveaux d'éducation avec:
            - Détails du niveau
            - Documents associés
            - Informations étudiant

    Raises:
        HTTPException:
            - 403: Permissions insuffisantes
            - 500: Erreur serveur interne
    """
    try:
        return student_education_level_service.get_all_student_education_levels(
            db, search=search, skip=skip, limit=limit
        )
    except HTTPException as http_ex:
        raise http_ex
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch student education levels: {str(e)}")


#asmin school
@router.get(
    "/get_by_student/{student_id}",
    response_model=list[student_education_level_schemas.StudentEducationLevel],
)
@require_permissions([PermissionEnum.READ_STUDENT_EDUCATION_LEVEL_SA, PermissionEnum.READ_STUDENT_EDUCATION_LEVEL], _or=True)
def read_student_education_levels(
    student_id: int,
    skip: Optional[int] = Query(None, description="Number of records to skip"),
    limit: Optional[int] = Query(
        None, description="Maximum number of records to retrieve"
    ),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Lister les niveaux d'éducation d'un étudiant (version admin école).

    Récupère les niveaux d'éducation d'un étudiant spécifique.
    Accessible aux administrateurs avec permission READ_STUDENT_EDUCATION_LEVEL_SA
    ou READ_STUDENT_EDUCATION_LEVEL.

    Args:
        student_id (int): ID de l'étudiant concerné
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): 
            Nombre maximum d'enregistrements à retourner (pagination)
        db (Session): Session de base de données
        current_user (User): Administrateur authentifié

    Returns:
        List[StudentEducationLevel]: 
            Liste des niveaux d'éducation de l'étudiant

    Raises:
        HTTPException:
            - 403: Permissions insuffisantes
            - 404: Étudiant non trouvé
    """
    student_education_levels = (
        student_education_level_service.get_student_education_levels_by_student(
            db, student_id=student_id, skip=skip, limit=limit
        )
    )
    return student_education_levels

# student
@router.get(
    "/{student_education_level_id}",
    response_model=student_education_level_schemas.StudentEducationLevel,
)
def read_student_education_level(
    student_education_level_id: int, db: Session = Depends(get_db)
):
    """
    Obtenir un niveau d'éducation spécifique par son ID.

    Récupère les détails complets d'un niveau d'éducation étudiant
    en fonction de son identifiant unique.

    Args:
        student_education_level_id (int): 
            ID unique du niveau d'éducation à récupérer
        db (Session): Session de base de données

    Returns:
        StudentEducationLevel: 
            Tous les détails du niveau d'éducation demandé

    Raises:
        HTTPException:
            - 404: Si le niveau d'éducation n'existe pas
    """
    db_student_education_level = (
        student_education_level_service.get_student_education_level(
            db, student_education_level_id=student_education_level_id
        )
    )
    return db_student_education_level

# student
@router.put(
    "/{student_education_level_id}",
    response_model=student_education_level_schemas.StudentEducationLevel,
)
def update_student_education_level(
    student_education_level_id: int,  # ID of the student education level to update
    studentEducationLevel: str = Form(...),  # Student education level data as a JSON string from the form
    diploma_file: Optional[UploadFile] = File(None),  # Optional diploma file
    grade_report_file: Optional[UploadFile] = File(None),  # Optional grade report file
    db: Session = Depends(get_db),  # Database session dependency
    current_student: student_schemas.Student = Depends(get_current_student),  # Authenticated student
):
    """
    Mettre à jour un niveau d'éducation étudiant.

    Permet à un étudiant de modifier les informations d'un niveau d'éducation existant,
    avec possibilité de mettre à jour les fichiers joints (diplôme, relevé de notes).

    Args:
        student_education_level_id (int): 
            ID du niveau d'éducation à mettre à jour
        studentEducationLevel (str): 
            Chaîne JSON représentant StudentEducationLevelInput avec:
            - name (str): Nom du niveau
            - education_level_id (int): ID du niveau
            - domain_id (int): ID du domaine
            - country_id (int): ID du pays
            - city_id (int): ID de la ville
            - school (str): Établissement
            - specialization (str): Spécialisation
            - is_current (bool): Niveau actuel
            - mention (str): Mention
            - mark (float): Note
            - total_marks (float): Note maximale
            - graduation_year (int): Année d'obtention
        diploma_file (Optional[UploadFile]): 
            Nouveau fichier de diplôme (remplace l'existant)
        grade_report_file (Optional[UploadFile]): 
            Nouveau fichier de relevé de notes (remplace l'existant)
        db (Session): Session de base de données
        current_student (Student): Étudiant authentifié

    Returns:
        StudentEducationLevel: Le niveau d'éducation mis à jour

    Raises:
        HTTPException:
            - 400: Erreur de traitement
            - 401: Non authentifié
            - 403: Non autorisé (n'appartient pas à l'étudiant)
            - 404: Niveau d'éducation non trouvé
            - 422: Validation des données échouée
    """
    try:
        # Parse the studentEducationLevel string into a Python object (JSON to dict)
        student_education_level_obj = student_education_level_schemas.StudentEducationLevelInput(
            **json.loads(studentEducationLevel)
        )

        # Update the student education level record in the database
        student_education_level_updated = student_education_level_service.update_student_education_level(
            db=db,
            student_education_level_id=student_education_level_id,
            student_education_level=student_education_level_obj,
            current_student=current_student,
        )

        # If a diploma file is provided, update it in the student's record
        if diploma_file:
            diploma_document = student_education_level_service.get_or_create_document_type(db=db, name="Diplome", short_name='diploma')
            if diploma_document:
                student_document_provided_service.upload_student_document_provided(
                    db=db,
                    student_id=current_student.id,
                    document_to_provide_id=diploma_document.id,
                    student_education_level_id=student_education_level_updated.id,
                    file=diploma_file,
                )

        # If a grade report file is provided, update it in the student's record
        if grade_report_file:
            grade_report_document = student_education_level_service.get_or_create_document_type(db=db, name="Relevee de note", short_name='grade_report')
            if grade_report_document:
                student_document_provided_service.upload_student_document_provided(
                    db=db,
                    student_id=current_student.id,
                    document_to_provide_id=grade_report_document.id,
                    student_education_level_id=student_education_level_updated.id,
                    file=grade_report_file,
                )

        return student_education_level_updated  # Return the updated student education level
    except ValidationError as e:
        raise HTTPException(
            status_code=422,
            detail=e.errors()
        )
    except HTTPException as e:
        raise e  # If an HTTPException is raised, re-raise it

    except Exception as e:
        # Rollback the transaction in case of an unexpected error
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTPException with error details

@router.put(
    "/update/{student_education_level_id}",
    response_model=student_education_level_schemas.StudentEducationLevel,
)
@require_permissions([PermissionEnum.UPDATE_STUDENT_EDUCATION_LEVEL])
def update_student_education_level(
    student_education_level_id: int,  # ID of the student education level to update
    studentEducationLevel: str = Form(...),  # Student education level data as a JSON string from the form
    diploma_file: Optional[UploadFile] = File(None),  # Optional diploma file
    grade_report_file: Optional[UploadFile] = File(None),  # Optional grade report file
    db: Session = Depends(get_db),  # Database session dependency
    current_user: user_schemas.User = Depends(get_current_user),

):
    """
    Mettre à jour un niveau d'éducation étudiant (admin).

    Version administrateur permettant de modifier un niveau d'éducation existant
    pour n'importe quel étudiant, avec gestion des fichiers joints.
    Nécessite la permission UPDATE_STUDENT_EDUCATION_LEVEL.

    Args:
        student_education_level_id (int): 
            ID du niveau d'éducation à mettre à jour
        studentEducationLevel (str): 
            Chaîne JSON représentant StudentEducationLevelByAdminInput avec:
            - student_id (int): ID de l'étudiant concerné
            - name (str): Nom du niveau
            - education_level_id (int): ID du niveau
            - domain_id (int): ID du domaine
            - country_id (int): ID du pays
            - city_id (int): ID de la ville
            - school (str): Établissement
            - specialization (str): Spécialisation
            - is_current (bool): Niveau actuel
            - mention (str): Mention
            - mark (float): Note
            - total_marks (float): Note maximale
            - graduation_year (int): Année d'obtention
        diploma_file (Optional[UploadFile]): 
            Nouveau fichier de diplôme
        grade_report_file (Optional[UploadFile]): 
            Nouveau fichier de relevé de notes
        db (Session): Session de base de données
        current_user (User): Administrateur authentifié

    Returns:
        StudentEducationLevel: Le niveau d'éducation mis à jour

    Raises:
        HTTPException:
            - 400: Erreur de traitement
            - 403: Permissions insuffisantes
            - 404: Étudiant ou niveau d'éducation non trouvé
            - 422: Validation des données échouée
    """
    try:
        # Parse the studentEducationLevel string into a Python object (JSON to dict)
        student_education_level_obj = student_education_level_schemas.StudentEducationLevelByAdminInput(
            **json.loads(studentEducationLevel)
        )
        
        student = student_service.get_student(db=db, student_id=student_education_level_obj.student_id)
        if not student:
            raise HTTPException(status_code=404, detail="No valid Student found")

        # Update the student education level record in the database
        student_education_level_updated = student_education_level_service.update_student_education_level(
            db=db,
            student_education_level_id=student_education_level_id,
            student_education_level=student_education_level_obj,
            current_student=student,
        )

        # If a diploma file is provided, update it in the student's record
        if diploma_file:
            diploma_document = student_education_level_service.get_or_create_document_type(db=db, name="Diplome", short_name='diploma')
            if diploma_document:
                student_document_provided_service.upload_student_document_provided(
                    db=db,
                    student_id=student_education_level_updated.student_id,
                    document_to_provide_id=diploma_document.id,
                    student_education_level_id=student_education_level_updated.id,
                    file=diploma_file,
                )

        # If a grade report file is provided, update it in the student's record
        if grade_report_file:
            grade_report_document = student_education_level_service.get_or_create_document_type(db=db, name="Relevee de note", short_name='grade_report')
            if grade_report_document:
                student_document_provided_service.upload_student_document_provided(
                    db=db,
                    student_id=student_education_level_updated.student_id,
                    document_to_provide_id=grade_report_document.id,
                    student_education_level_id=student_education_level_updated.id,
                    file=grade_report_file,
                )

        return student_education_level_updated  # Return the updated student education level
    except ValidationError as e:
        raise HTTPException(
            status_code=422,
            detail=e.errors()
        )
    except HTTPException as e:
        raise e  # If an HTTPException is raised, re-raise it

    except Exception as e:
        # Rollback the transaction in case of an unexpected error
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTPException with error details


# student
@router.delete("/{student_education_level_id}")
def delete_student_education_level(
    student_education_level_id: int, db: Session = Depends(get_db)
):
    """
    Supprimer un niveau d'éducation étudiant.

    Endpoint pour supprimer définitivement un niveau d'éducation
    à partir de son identifiant unique.

    Args:
        student_education_level_id (int): 
            ID du niveau d'éducation à supprimer
        db (Session): Session de base de données

    Returns:
        dict: Message de confirmation de suppression
            {
                "message": "Student education level deleted successfully",
                "id": student_education_level_id
            }

    Raises:
        HTTPException:
            - 404: Si le niveau d'éducation n'existe pas
    """
    return student_education_level_service.delete_student_education_level(
        db=db, student_education_level_id=student_education_level_id
    )


# admin
@router.put(
    "/change_status/{student_education_level_id}",
    response_model=student_education_level_schemas.StudentEducationLevel,
)
@require_permissions([PermissionEnum.UPDATE_STUDENT_EDUCATION_LEVEL])
def change_status(
    student_education_level_id: int,
    student_education_level: student_education_level_schemas.StudentEducationLevelStatusInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Changer le statut de validation d'un niveau d'éducation.

    Permet à un administrateur de marquer un niveau d'éducation comme
    "Validé" ou "Non validé". Nécessite la permission UPDATE_STUDENT_EDUCATION_LEVEL.

    Args:
        student_education_level_id (int): 
            ID du niveau d'éducation à modifier
        student_education_level (StudentEducationLevelStatusInput): 
            Nouveau statut contenant:
            - is_valid (bool): True si validé, False sinon
            - comment (Optional[str]): Commentaire sur la validation
        db (Session): Session de base de données
        current_user (User): Administrateur authentifié

    Returns:
        StudentEducationLevel: 
            Le niveau d'éducation avec son nouveau statut

    Raises:
        HTTPException:
            - 403: Permissions insuffisantes
            - 404: Niveau d'éducation non trouvé
    """
    return student_education_level_service.change_status(
        db=db,
        student_education_level_id=student_education_level_id,
        student_education_level=student_education_level,
    )

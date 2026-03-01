from sqlalchemy.orm import Session
from sqlalchemy import or_, select, case

from fastapi import HTTPException, File, UploadFile, Form
from app.models.v1.student_document_provided import (
    StudentDocumentProvided as StudentDocumentProvidedModel,
)
from app.models.v1.student import Student as StudentModel
from app.models.v1.domain import Domain as DomainModel
from app.models.v1.motif import Motif as MotifModel
from app.models.v1.document_to_provide import (
    DocumentToProvide as DocumentToProvideModel,
)
from app.models.v1.setting import Setting as SettingModel
from app.models.v1.template_letter import TemplateLetterType
from app.schemas.v1 import (
    student_document_provided as student_document_provided_schemas,
)
from app.models.v1.student_notification import StudentNotification as StudentNotificationModel

from app.utils.config import settings
from app.models.v1.student_document_provided import DocumentType
import shutil
import os
import uuid
from typing import Any, Dict, List, Optional
from fastapi.responses import FileResponse
from app.models.v1.student_filiere import Status
from app.models.v1.notification_setting import (
    NotificationSetting as NotificationSettingModel,
)
from app.models.v1.student_notification import (
    StudentNotification as StudentNotificationModel,
)
from app.utils.enums.template_enum import TemplateEnum
from app.utils.mail_sms import send_email, send_sms
from app.models.v1.notification import Notification as NotificationModel
from app.models.v1.notification import NotificationType
from app.schemas.v1 import notification as notification_schemas
from app.services.v1.notification_service import create_notification
from app.models.v1.student_education_level import StudentEducationLevel as StudentEducationLevelModel, Mention
from sqlalchemy.sql import func
import mimetypes

from app.utils.template_letter import TemplateLetterUtil
from app.models.v1.student_education_level import StudentEducationLevel as StudentEducationLevelModel


# Function to upload a student document
def upload_student_document_provided(
    db: Session,
    student_id: int = Form(...),  # Form field for student_id
    document_to_provide_id: int = Form(...),  # Form field for document_to_provide_id
    student_education_level_id: Optional[int] = None,  # Accept as string first
    is_valid: Optional[bool] = False,
    file: Optional[UploadFile] = File(None),
):

    # Uploads or updates a student-provided document. If the document already exists for the given session and document type, it is updated.

    try:
        # Retrieve the student and document to be provided
        student = db.query(StudentModel).filter(StudentModel.id == student_id).first()
        document_to_provide = (
            db.query(DocumentToProvideModel)
            .filter(DocumentToProvideModel.id == document_to_provide_id)
            .first()
        )

        # Check for the existence of both the student and the document
        if not student:
            raise HTTPException(
                status_code=404, detail="No valid Student session found"
            )
        if not document_to_provide:
            raise HTTPException(
                status_code=404, detail="No valid Document provided found"
            )

        # Retrieve the current session setting to associate with the document
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Create the upload directory if it doesn't exist
        if not os.path.exists(settings.UPLOAD_DIRECTORY):
            os.makedirs(settings.UPLOAD_DIRECTORY)

        if student_education_level_id is not None:
            # Check if the document already exists for the current session and student
            db_student_document_provided = (
                db.query(StudentDocumentProvidedModel)
                .filter(StudentDocumentProvidedModel.student_id == student_id)
                .filter(
                    StudentDocumentProvidedModel.document_to_provide_id
                    == document_to_provide_id
                )
                .filter(
                    StudentDocumentProvidedModel.student_education_level_id
                    == student_education_level_id
                )
                .filter(
                    StudentDocumentProvidedModel.document_type == DocumentType.online
                )
                .first()
            )
        else:
            # Check if the document already exists for the current session and student
            db_student_document_provided = (
                db.query(StudentDocumentProvidedModel)
                .filter(StudentDocumentProvidedModel.student_id == student_id)
                .filter(
                    StudentDocumentProvidedModel.document_to_provide_id
                    == document_to_provide_id
                )
                .filter(
                    StudentDocumentProvidedModel.document_type == DocumentType.online
                )
                .first()
            )

        if is_valid:
            status = Status.valid
        else:
            status = Status.pending

        # If a file is provided, process the file upload
        if file:
            # Generate a unique filename using UUID
            file_extension = file.filename.split(".")[-1]
            unique_filename = (
                f"{uuid.uuid4()}.{file_extension}"  # Create a unique filename
            )
            file_location = f"{settings.UPLOAD_DIRECTORY}/{unique_filename}"  # Full path with unique name

            # Save the file to the specified location
            with open(file_location, "wb+") as file_object:
                shutil.copyfileobj(file.file, file_object)

            # Update existing document or create a new one with the file information
            if db_student_document_provided:
                db_student_document_provided.document_type = DocumentType.online
                db_student_document_provided.filename = unique_filename
                db_student_document_provided.file_path = file_location
                db_student_document_provided.status = status
            else:
                if student_education_level_id is not None:
                    db_student_document_provided = StudentDocumentProvidedModel(
                        document_type=DocumentType.online,
                        student_id=student_id,
                        document_to_provide_id=document_to_provide_id,
                        student_education_level_id=student_education_level_id,
                        filename=unique_filename,
                        file_path=file_location,
                        status=status,
                    )
                    db.add(db_student_document_provided)
                else:

                    db_student_document_provided = StudentDocumentProvidedModel(
                        document_type=DocumentType.online,
                        student_id=student_id,
                        document_to_provide_id=document_to_provide_id,
                        filename=unique_filename,
                        file_path=file_location,
                        status=status,
                    )
                    db.add(db_student_document_provided)

        # If no file is provided, update or create a record without file info
        else:
            if db_student_document_provided:
                db_student_document_provided.document_type = DocumentType.online
                db_student_document_provided.status = status
            else:
                if student_education_level_id is not None:
                    db_student_document_provided = StudentDocumentProvidedModel(
                        document_type=DocumentType.online,
                        student_id=student_id,
                        document_to_provide_id=document_to_provide_id,
                        student_education_level_id=student_education_level_id,
                        status=status,
                    )
                    db.add(db_student_document_provided)
                else:

                    db_student_document_provided = StudentDocumentProvidedModel(
                        document_type=DocumentType.online,
                        student_id=student_id,
                        document_to_provide_id=document_to_provide_id,
                        status=status,
                    )
                    db.add(db_student_document_provided)

        # Commit changes to the database and refresh the object
        db.commit()
        db.refresh(db_student_document_provided)

        return db_student_document_provided
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback in case of an error
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Function to create or update a student document provided
def create_student_document_provided(
    db: Session,
    student_document_provided: student_document_provided_schemas.StudentDocumentProvidedInput,
):

    try:
        # Retrieve the student and document to provide
        student = (
            db.query(StudentModel)
            .filter(StudentModel.id == student_document_provided.student_id)
            .first()
        )
        document_to_provide = (
            db.query(DocumentToProvideModel)
            .filter(
                DocumentToProvideModel.id
                == student_document_provided.document_to_provide_id
            )
            .first()
        )

        # Check for the existence of both the student and document
        if not student:
            raise HTTPException(status_code=404, detail="No valid Student found")
        if not document_to_provide:
            raise HTTPException(
                status_code=404, detail="No valid Document Provided found"
            )

        # Validate the copies_number
        if (
            student_document_provided.copies_number is None
            or student_document_provided.copies_number <= 0
        ):
            raise HTTPException(
                status_code=400, detail="Copies number must be greater than 0."
            )
        if student_document_provided.copies_number > document_to_provide.copies_number:
            raise HTTPException(
                status_code=400, detail="Copies number exceeds the allowed maximum."
            )

        # Retrieve the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Check if a document record already exists for the given session and document
        db_student_document_provided = (
            db.query(StudentDocumentProvidedModel)
            .filter(
                StudentDocumentProvidedModel.student_id
                == student_document_provided.student_id
            )
            .filter(
                StudentDocumentProvidedModel.document_to_provide_id
                == student_document_provided.document_to_provide_id
            )
            .filter(StudentDocumentProvidedModel.document_type == DocumentType.physique)
            .first()
        )

        # If it exists, update the existing record
        if db_student_document_provided:
            db_student_document_provided.document_type = DocumentType.physique
            db_student_document_provided.student_id = (
                student_document_provided.student_id
            )
            db_student_document_provided.document_to_provide_id = (
                student_document_provided.document_to_provide_id
            )
            db_student_document_provided.copies_number = (
                student_document_provided.copies_number
            )
        else:
            # If it doesn't exist, create a new record
            db_student_document_provided = StudentDocumentProvidedModel(
                document_type=DocumentType.physique,
                student_id=student_document_provided.student_id,
                copies_number=student_document_provided.copies_number,
                document_to_provide_id=student_document_provided.document_to_provide_id,
            )
            db.add(db_student_document_provided)

        # Commit changes to the database and refresh the object
        db.commit()
        db.refresh(db_student_document_provided)

        return db_student_document_provided
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback in case of an error
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_student_documents_provided(
    db: Session,
    skip: int,
    limit: int,
    document_type: Optional[DocumentType] = None,
    student_education_level_id: Optional[int] = None,
    student_id: Optional[int] = None,
):

    # Retrieves a list of student documents provided based on filtering criteria.

    try:
        query = db.query(StudentDocumentProvidedModel).join(DocumentToProvideModel)

        # Filter by student ID
        if student_id:
            query = query.filter(StudentDocumentProvidedModel.student_id == student_id)

        # Filter by student education level ID
        if student_education_level_id is not None:
            query = query.filter(
                StudentDocumentProvidedModel.student_education_level_id
                == student_education_level_id
            )

        # Filter by document type
        if document_type:
            query = query.filter(
                StudentDocumentProvidedModel.document_type == document_type
            )

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        # Apply pagination and return the results
        student_documents_provided = query.all()
        return student_documents_provided
    except HTTPException as e:
        raise e
    except Exception as e:
        print(e)
        db.rollback()  # Rollback in case of an error
        raise HTTPException(status_code=400, detail=str(e))


def get_student_documents_provided_formated(
    db: Session,
    skip: int,
    limit: int,
    document_type: Optional[DocumentType] = None,
    student_education_level_id: Optional[int] = None,
):
    """
    Récupère les documents fournis par les étudiants et les organise en deux catégories:
    1. Documents groupés par niveaux d'éducation
    2. Autres documents sans niveau d'éducation associé
    Les documents en attente (pending) les plus anciens apparaissent en premier.
    """
    try:
        # Structure pour le résultat final
        result = {
            "studentEducationLevelDocumentProvided": [],
            "studentDocumentProvided": []
        }
        
        # Base de la requête pour tous les documents
        base_query = db.query(StudentDocumentProvidedModel)
        
        # Filtres communs
        if document_type:
            base_query = base_query.filter(StudentDocumentProvidedModel.document_type == document_type)
        
        # 1. Récupérer les documents liés aux niveaux d'éducation
        # D'abord récupérer tous les niveaux d'éducation distincts
        education_levels_query = db.query(StudentEducationLevelModel)
        
        if student_education_level_id is not None:
            education_levels_query = education_levels_query.filter(
                StudentEducationLevelModel.id == student_education_level_id
            )
        
        # Récupérer tous les niveaux d'éducation
        education_levels = education_levels_query.all()
        
        # Pour chaque niveau d'éducation, récupérer les documents associés
        for edu_level in education_levels:
            docs_query = base_query.filter(
                StudentDocumentProvidedModel.student_education_level_id == edu_level.id
            )
            
            # Trier par statut (pending en premier) puis par date de création (plus ancien en premier)
            docs_query = docs_query.order_by(
                case(
                    (StudentDocumentProvidedModel.status == Status.pending, 0),
                    else_=1
                ),
                StudentDocumentProvidedModel.created_at
            )
            
            # Appliquer la pagination au niveau de la requête
            if skip is not None:
                docs_query = docs_query.offset(skip)
            if limit is not None:
                docs_query = docs_query.limit(limit)
            
            documents = docs_query.all()
            
            # Ajouter ce niveau d'éducation avec ses documents à la liste
            if documents:  # Seulement s'il y a des documents
                result["studentEducationLevelDocumentProvided"].append({
                    "educationLevel": edu_level,
                    "documents": documents
                })
        
        # 2. Récupérer les autres documents (sans niveau d'éducation associé)
        other_docs_query = base_query.filter(
            StudentDocumentProvidedModel.student_education_level_id.is_(None)
        )
        
        # Appliquer le même tri
        other_docs_query = other_docs_query.order_by(
            case(
                (StudentDocumentProvidedModel.status == Status.pending, 0),
                else_=1
            ),
            StudentDocumentProvidedModel.created_at
        )
        
        # Appliquer la pagination
        if skip is not None:
            other_docs_query = other_docs_query.offset(skip)
        if limit is not None:
            other_docs_query = other_docs_query.limit(limit)
        
        # Exécuter la requête et stocker les résultats
        result["studentDocumentProvided"] = other_docs_query.all()
        
        return result
    
    except HTTPException as e:
        raise e
    except Exception as e:
        print(e)
        db.rollback()  # Rollback en cas d'erreur
        raise HTTPException(status_code=400, detail=str(e))

def get_other_student_documents(
    db: Session,
    skip: Optional[int] = None,
    limit: Optional[int] = None,
    # document_type: Optional[DocumentType] = None,
    status: Optional[Status] = None,
    search: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Récupère les documents fournis par les étudiants qui ne sont PAS associés à des niveaux d'éducation.
    Les documents en attente (pending) les plus anciens apparaissent en premier.
    
    Args:
        db: Session de base de données SQLAlchemy
        skip: Nombre d'éléments à sauter (pagination)
        limit: Nombre maximum d'éléments à retourner (pagination)
        document_type: Type de document à filtrer (optionnel)
        status: Statut du document à filtrer (optionnel)
        search: Terme de recherche pour filtrer les résultats (optionnel)
        
    Returns:
        Un dictionnaire contenant la liste des documents et le nombre total
        {
            "items": liste des documents sans niveau d'éducation associé,
            "total_count": nombre total d'éléments
        }
    """
    try:
        # Base de la requête pour les documents sans niveau d'éducation
        base_query = db.query(StudentDocumentProvidedModel).filter(
            StudentDocumentProvidedModel.student_education_level_id.is_(None)
        )
        
        # Appliquer le filtre sur le type de document si spécifié
        # if document_type:
        #     base_query = base_query.filter(StudentDocumentProvidedModel.document_type == document_type)
        
        # Appliquer le filtre sur le statut si spécifié
        if status:
            base_query = base_query.filter(StudentDocumentProvidedModel.status == status)
        
        # Appliquer le filtre de recherche si spécifié
        if search:
            # Joindre avec la table des étudiants pour rechercher dans les noms des étudiants
            base_query = base_query.join(StudentModel, StudentDocumentProvidedModel.student_id == StudentModel.id)
            
            # Joindre avec la table des documents à fournir pour rechercher dans les noms des documents
            base_query = base_query.join(DocumentToProvideModel, 
                                         StudentDocumentProvidedModel.document_to_provide_id == DocumentToProvideModel.id)
            
            # Créer un filtre de recherche sur plusieurs colonnes
            search_filter = or_(
                StudentModel.first_name.ilike(f"%{search}%"),
                StudentModel.last_name.ilike(f"%{search}%"),
                StudentModel.email.ilike(f"%{search}%"),
                DocumentToProvideModel.name.ilike(f"%{search}%")
            )
            
            base_query = base_query.filter(search_filter)
        
        # Calculer le nombre total avant d'appliquer la pagination
        total_count = base_query.count()
        
        # Créer une copie de la requête pour appliquer le tri et la pagination
        query = base_query.order_by(
            case(
                (StudentDocumentProvidedModel.status == Status.pending, 0),
                else_=1
            ),
            StudentDocumentProvidedModel.created_at
        )
        
        # Appliquer la pagination
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)
        
        # Exécuter la requête et récupérer les résultats
        items = query.all()
        
        # Retourner le dictionnaire contenant les items et le total
        return {
            "items": items,
            "total_count": total_count
        }
    
    except HTTPException as e:
        raise e
    except Exception as e:
        print(e)
        db.rollback()  # Rollback en cas d'erreur
        raise HTTPException(status_code=400, detail=str(e))



def get_other_student_documents_student(
    db: Session,
    skip: Optional[int] = None,
    limit: Optional[int] = None,
    # document_type: Optional[DocumentType] = None,
    status: Optional[Status] = None,
    search: Optional[str] = None,
    student_id:Optional[int] = None,
) -> Dict[str, Any]:
    """
    Récupère les documents fournis par les étudiants qui ne sont PAS associés à des niveaux d'éducation.
    Les documents en attente (pending) les plus anciens apparaissent en premier.
    
    Args:
        db: Session de base de données SQLAlchemy
        skip: Nombre d'éléments à sauter (pagination)
        limit: Nombre maximum d'éléments à retourner (pagination)
        document_type: Type de document à filtrer (optionnel)
        status: Statut du document à filtrer (optionnel)
        search: Terme de recherche pour filtrer les résultats (optionnel)
        
    Returns:
        Un dictionnaire contenant la liste des documents et le nombre total
        {
            "items": liste des documents sans niveau d'éducation associé,
            "total_count": nombre total d'éléments
        }
    """
    try:
        # Base de la requête pour les documents sans niveau d'éducation
        base_query = db.query(StudentDocumentProvidedModel).filter(
            StudentDocumentProvidedModel.student_education_level_id.is_(None),
            StudentDocumentProvidedModel.student_id == student_id
        )
        
        # Appliquer le filtre sur le type de document si spécifié
        # if document_type:
        #     base_query = base_query.filter(StudentDocumentProvidedModel.document_type == document_type)
        
        # Appliquer le filtre sur le statut si spécifié
        if status:
            base_query = base_query.filter(StudentDocumentProvidedModel.status == status)
        
        # Appliquer le filtre de recherche si spécifié
        if search:
            # Joindre avec la table des étudiants pour rechercher dans les noms des étudiants
            base_query = base_query.join(StudentModel, StudentDocumentProvidedModel.student_id == StudentModel.id)
            
            # Joindre avec la table des documents à fournir pour rechercher dans les noms des documents
            base_query = base_query.join(DocumentToProvideModel, 
                                         StudentDocumentProvidedModel.document_to_provide_id == DocumentToProvideModel.id)
            
            # Créer un filtre de recherche sur plusieurs colonnes
            search_filter = or_(
                StudentModel.first_name.ilike(f"%{search}%"),
                StudentModel.last_name.ilike(f"%{search}%"),
                StudentModel.email.ilike(f"%{search}%"),
                DocumentToProvideModel.name.ilike(f"%{search}%")
            )
            
            base_query = base_query.filter(search_filter)
        
        # Calculer le nombre total avant d'appliquer la pagination
        total_count = base_query.count()
        
        # Créer une copie de la requête pour appliquer le tri et la pagination
        query = base_query.order_by(
            case(
                (StudentDocumentProvidedModel.status == Status.pending, 0),
                else_=1
            ),
            StudentDocumentProvidedModel.created_at
        )
        
        # Appliquer la pagination
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)
        
        # Exécuter la requête et récupérer les résultats
        items = query.all()
        
        # Retourner le dictionnaire contenant les items et le total
        return {
            "items": items,
            "total_count": total_count
        }
    
    except HTTPException as e:
        raise e
    except Exception as e:
        print(e)
        db.rollback()  # Rollback en cas d'erreur
        raise HTTPException(status_code=400, detail=str(e))

def get_education_level_documents(
    db: Session,
    skip: Optional[int] = None,
    limit: Optional[int] = None,
    status: Optional[Status] = None,
    search: Optional[str] = None,
    student_id: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Récupère les niveaux d'éducation des étudiants avec leurs documents associés.
    Les niveaux d'éducation sont triés selon que leurs documents associés ont un statut
    pending (en attente), avec les plus récents en premier.
    
    Args:
        db: Session de base de données SQLAlchemy
        skip: Nombre d'éléments à sauter (pagination)
        limit: Nombre maximum d'éléments à retourner (pagination)
        status: Statut des documents à filtrer (optionnel)
        search: Terme de recherche pour filtrer les résultats (optionnel)
        
    Returns:
        Un dictionnaire contenant la liste des niveaux d'éducation et le nombre total
        {
            "items": liste des niveaux d'éducation avec leurs documents,
            "total_count": nombre total d'éléments
        }
    """
    try:
        # Déterminer le statut à filtrer
        filter_status = status if status else Status.pending
        
        # Construction de la sous-requête pour les IDs des niveaux d'éducation
        # Cette approche permet d'éviter le problème de DISTINCT avec ORDER BY
        education_level_ids_query = db.query(StudentEducationLevelModel.id)
        
        # Joindre avec les documents pour s'assurer qu'il y a au moins un document
        education_level_ids_query = education_level_ids_query.join(
            StudentDocumentProvidedModel,
            StudentEducationLevelModel.id == StudentDocumentProvidedModel.student_education_level_id
        )
        
        # Appliquer le filtre de statut si spécifié
        if status:
            education_level_ids_query = education_level_ids_query.filter(
                StudentDocumentProvidedModel.status == status
            )
            
         # Appliquer le filtre de student_id
        if student_id:
            education_level_ids_query = education_level_ids_query.filter(
                StudentDocumentProvidedModel.student_id == student_id
            )
        
        # Appliquer le filtre de recherche si spécifié
        if search:
            education_level_ids_query = education_level_ids_query.join(
                StudentModel, 
                StudentEducationLevelModel.student_id == StudentModel.id
            ).join(
                DocumentToProvideModel, 
                StudentDocumentProvidedModel.document_to_provide_id == DocumentToProvideModel.id
            ).filter(
                or_(
                    StudentModel.first_name.ilike(f"%{search}%"),
                    StudentModel.last_name.ilike(f"%{search}%"),
                    DocumentToProvideModel.name.ilike(f"%{search}%"),
                    StudentEducationLevelModel.name.ilike(f"%{search}%")
                )
            )
        
        # Obtenir les IDs uniques
        education_level_ids = education_level_ids_query.distinct().all()
        education_level_ids = [id[0] for id in education_level_ids]
        
        # Compter le nombre total d'éléments
        total_count = len(education_level_ids)
        
        # Sous-requête pour identifier les dates des documents les plus récents par niveau d'éducation
        pending_dates_subquery = db.query(
            StudentEducationLevelModel.id.label('edu_level_id'),
            func.max(StudentDocumentProvidedModel.created_at).label('newest_pending_date')
        ).join(
            StudentDocumentProvidedModel,
            StudentEducationLevelModel.id == StudentDocumentProvidedModel.student_education_level_id
        ).filter(
            StudentDocumentProvidedModel.status == filter_status,
            StudentEducationLevelModel.id.in_(education_level_ids)
        ).group_by(
            StudentEducationLevelModel.id
        ).subquery()
        
        # Requête principale pour les niveaux d'éducation avec les dates des documents en attente
        main_query = db.query(
            StudentEducationLevelModel,
            pending_dates_subquery.c.newest_pending_date
        ).outerjoin(
            pending_dates_subquery,
            StudentEducationLevelModel.id == pending_dates_subquery.c.edu_level_id
        ).filter(
            StudentEducationLevelModel.id.in_(education_level_ids)
        ).order_by(
            # D'abord on trie par présence de documents en attente (ceux avec pending d'abord)
            pending_dates_subquery.c.newest_pending_date.isnot(None).desc(),
            # Ensuite, pour ceux avec des documents en attente, on trie par date du plus récent
            pending_dates_subquery.c.newest_pending_date.desc(),
            # Enfin, pour les autres, on trie par date de création du niveau d'éducation (plus récent d'abord)
            StudentEducationLevelModel.created_at.desc()
        )
        
        # Appliquer la pagination
        if skip is not None:
            main_query = main_query.offset(skip)
        if limit is not None:
            main_query = main_query.limit(limit)
        
        # Exécuter la requête et extraire les niveaux d'éducation
        education_levels_with_dates = main_query.all()
        education_levels = [item[0] for item in education_levels_with_dates]
        
        # Résultat final
        result_education_levels = []
        
        # Pour chaque niveau d'éducation, récupérer ses documents associés
        for edu_level in education_levels:
            # Préparer les filtres de documents
            doc_query_filters = [
                StudentDocumentProvidedModel.student_education_level_id == edu_level.id
            ]
            
            if status:
                doc_query_filters.append(StudentDocumentProvidedModel.status == status)
            
            # Récupérer les documents associés avec priorité aux documents en attente
            documents = db.query(StudentDocumentProvidedModel).filter(
                *doc_query_filters
            ).order_by(
                # Les documents en attente (pending) d'abord si pas de statut spécifié
                case(
                    (StudentDocumentProvidedModel.status == filter_status, 0),
                    else_=1
                ),
                # Puis par date de création (les plus récents d'abord)
                StudentDocumentProvidedModel.created_at.desc()
            ).all()
            
            # Ajouter ce niveau d'éducation s'il a des documents
            if documents:
                # Attacher les documents au modèle du niveau d'éducation
                setattr(edu_level, 'documents', documents)
                result_education_levels.append(edu_level)
        
        # Return dictionary with items and total count
        return {
            "items": result_education_levels,
            "total_count": total_count
        }
    
    except HTTPException as e:
        raise e
    except Exception as e:
        print(e)
        db.rollback()  # Rollback en cas d'erreur
        raise HTTPException(status_code=400, detail=str(e))

def get_student_document_provided(db: Session, student_document_provided_id: int):

    # Retrieves a specific student document provided by its ID.

    try:
        db_student_document_provided = (
            db.query(StudentDocumentProvidedModel)
            .filter(StudentDocumentProvidedModel.id == student_document_provided_id)
            .first()
        )

        if db_student_document_provided is None:
            raise HTTPException(
                status_code=404, detail="Student Document Provided not found"
            )

        return db_student_document_provided
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback in case of an error
        raise HTTPException(status_code=400, detail=str(e))


def download_student_document_provided(db: Session, student_document_provided_id: int):
    """Downloads a provided document for a specific student based on the document ID."""
    
    try:
        # Retrieve the student document provided from the database
        db_student_document_provided = (
            db.query(StudentDocumentProvidedModel)
            .filter(StudentDocumentProvidedModel.id == student_document_provided_id)
            .first()
        )

        if db_student_document_provided is None:
            raise HTTPException(
                status_code=404, detail="Student Document Provided not found"
            )

        # Check if file_path is None or empty
        if not db_student_document_provided.file_path or db_student_document_provided.file_path.strip() == "":
            raise HTTPException(
                status_code=404, detail="No file associated with this document"
            )

        # Check if the file exists
        if not os.path.exists(db_student_document_provided.file_path):
            raise HTTPException(
                status_code=404, 
                detail=f"File not found on server at path: {db_student_document_provided.file_path}"
            )

        # Check if filename is None or empty and set a default if needed
        filename = db_student_document_provided.filename
        if not filename or filename.strip() == "":
            # Extract filename from the path or use a default name
            filename = os.path.basename(db_student_document_provided.file_path) or "document.pdf"

        # Include Content-Disposition header for download
        headers = {
            "Content-Disposition": f'attachment; filename="{filename}"'
        }

        # Return the file as a response for download
        return FileResponse(
            db_student_document_provided.file_path,
            media_type="application/octet-stream",
            filename=filename,
            headers=headers,
        )
    except HTTPException as e:
        # Log the error for debugging
        print(f"HTTPException: {e.detail}")
        raise e
    except Exception as e:
        # Log the error for debugging
        print(f"Exception: {str(e)}")
        db.rollback()  # Rollback in case of an error
        raise HTTPException(status_code=400, detail=str(e))
    
def download_student_document_by_type(
    db: Session, student_education_level_id: int, type: str
):
    """
    Télécharge ou affiche (pour un PDF) un document fourni pour un étudiant donné.
    Le type MIME et le mode d'affichage (inline pour un PDF, attachment pour le reste)
    sont définis en fonction de l'extension du fichier.
    """
    try:
        # Récupérer le document depuis la base de données
        db_student_document_provided = (
            db.query(StudentDocumentProvidedModel)
            .join(DocumentToProvideModel)
            .filter(
                StudentDocumentProvidedModel.student_education_level_id
                == student_education_level_id
            )
            .filter(DocumentToProvideModel.short_name == type)
            .first()
        )

        if db_student_document_provided is None:
            raise HTTPException(
                status_code=404, detail="Student Document Provided not found"
            )

        # Vérifier l'existence du fichier sur le disque
        if not os.path.exists(db_student_document_provided.file_path):
            raise HTTPException(status_code=404, detail="File not found")

        # Déterminer le type MIME à partir du nom du fichier
        mime_type, _ = mimetypes.guess_type(db_student_document_provided.filename)
        if mime_type is None:
            mime_type = "application/octet-stream"

        # Pour les PDF, on affiche le fichier inline ; pour les autres, on force le téléchargement.
        disposition = (
            "inline"
            if db_student_document_provided.filename.lower().endswith(".pdf")
            else "attachment"
        )
        headers = {
            "Content-Disposition": f'{disposition}; filename="{db_student_document_provided.filename}"'
        }

        # Retourner le fichier via FileResponse
        return FileResponse(
            path=db_student_document_provided.file_path,
            media_type=mime_type,
            filename=db_student_document_provided.filename,
            headers=headers,
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # En cas d'erreur, rollback de la transaction
        raise HTTPException(status_code=400, detail=str(e))


def get_student_document_by_type(
    db: Session, student_education_level_id: int, type: str
):

    try:
        # Récupérer le document depuis la base de données
        db_student_document_provided = (
            db.query(StudentDocumentProvidedModel)
            .join(DocumentToProvideModel)
            .filter(
                StudentDocumentProvidedModel.student_education_level_id
                == student_education_level_id
            )
            .filter(DocumentToProvideModel.short_name == type)
            .first()
        )

        if db_student_document_provided is None:
            raise HTTPException(
                status_code=404, detail="Student Document Provided not found"
            )
        return db_student_document_provided
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # En cas d'erreur, rollback de la transaction
        raise HTTPException(status_code=400, detail=str(e))


def update_student_document_provided(
    db: Session,
    student_document_provided_id: int,
    student_id: int = Form(...),  # Form field for student_id
    document_to_provide_id: int = Form(...),  # Form field for document_to_provide_id
    file: Optional[UploadFile] = File(None),
):

    # Updates a student document provided, optionally with a new file.

    try:
        student = db.query(StudentModel).filter(StudentModel.id == student_id).first()
        document_to_provide = (
            db.query(DocumentToProvideModel)
            .filter(DocumentToProvideModel.id == document_to_provide_id)
            .first()
        )

        if not student:
            raise HTTPException(status_code=404, detail="No valid Student found")
        if not document_to_provide:
            raise HTTPException(
                status_code=404, detail="No valid Document Provided found"
            )

        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Ensure the upload directory exists
        os.makedirs(settings.UPLOAD_DIRECTORY, exist_ok=True)

        db_student_document_provided = (
            db.query(StudentDocumentProvidedModel)
            .filter(
                StudentDocumentProvidedModel.id == student_document_provided_id,
                StudentDocumentProvidedModel.document_type == DocumentType.online,
            )
            .first()
        )

        if db_student_document_provided is None:
            raise HTTPException(
                status_code=404, detail="Student Document Provided not found"
            )

        if file:
            # Generate a unique filename using UUID
            file_extension = file.filename.split(".")[-1]
            unique_filename = f"{uuid.uuid4()}.{file_extension}"
            file_location = os.path.join(settings.UPLOAD_DIRECTORY, unique_filename)

            # Save the file to disk
            with open(file_location, "wb+") as file_object:
                shutil.copyfileobj(file.file, file_object)

            # Update the document properties
            db_student_document_provided.filename = unique_filename
            db_student_document_provided.file_path = file_location

        # Update student and document properties
        db_student_document_provided.student_id = student_id
        db_student_document_provided.document_to_provide_id = document_to_provide_id

        db.commit()
        db.refresh(db_student_document_provided)
        return db_student_document_provided
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def update_physique_student_document_provided(
    db: Session,
    student_document_provided_id: int,
    student_document_provided: student_document_provided_schemas.StudentDocumentProvidedInput,
):

    # Updates the physical student document provided.

    try:
        student = (
            db.query(StudentModel)
            .filter(StudentModel.id == student_document_provided.student_id)
            .first()
        )
        document_to_provide = (
            db.query(DocumentToProvideModel)
            .filter(
                DocumentToProvideModel.id
                == student_document_provided.document_to_provide_id
            )
            .first()
        )

        if not student:
            raise HTTPException(status_code=404, detail="No valid Student found")
        if not document_to_provide:
            raise HTTPException(
                status_code=404, detail="No valid Document Provided found"
            )

        # Validate the copies_number
        if student_document_provided.copies_number <= 0:
            raise HTTPException(
                status_code=400, detail="Copies number must be greater than 0."
            )
        if student_document_provided.copies_number > document_to_provide.copies_number:
            raise HTTPException(
                status_code=400, detail="Copies number exceeds the allowed maximum."
            )

        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        db_student_document_provided = (
            db.query(StudentDocumentProvidedModel)
            .filter(
                StudentDocumentProvidedModel.id == student_document_provided_id,
                StudentDocumentProvidedModel.document_type == DocumentType.physique,
            )
            .first()
        )

        if db_student_document_provided is None:
            raise HTTPException(
                status_code=404, detail="Student Document Provided not found"
            )

        # Update the document properties
        db_student_document_provided.student_id = student_document_provided.student_id
        db_student_document_provided.document_to_provide_id = (
            student_document_provided.document_to_provide_id
        )
        db_student_document_provided.copies_number = (
            student_document_provided.copies_number
        )

        db.commit()
        db.refresh(db_student_document_provided)
        return db_student_document_provided
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def delete_student_document_provided(
    db: Session, student_document_provided_id: int
) -> bool:

    # Deletes a student document provided by its ID.

    try:
        student_document_provided = (
            db.query(StudentDocumentProvidedModel)
            .filter_by(id=student_document_provided_id)
            .first()
        )

        if not student_document_provided:
            raise HTTPException(
                status_code=404, detail="Student Document Provided not found"
            )

        db.delete(student_document_provided)
        db.commit()
        return True
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Update the change_status function to handle rejection_reason
def change_status(
    db: Session,
    student_document_provided_id: int,
    student_document_provided: student_document_provided_schemas.StudentDocumentProvidedStatusInput,
):

    # Changes the status of a student document provided.
    try:
        db_student_document_provided = (
            db.query(StudentDocumentProvidedModel)
            .filter(StudentDocumentProvidedModel.id == student_document_provided_id)
            .first()
        )

        if not db_student_document_provided:
            raise HTTPException(
                status_code=404, detail="Student Document Provided not found"
            )

        if db_student_document_provided.status != Status.pending:
            raise HTTPException(
                status_code=400, detail="Cannot change status of this record"
            )

        # Update the status
        db_student_document_provided.status = student_document_provided.status

        db.commit()
        db.refresh(db_student_document_provided)

        if db_student_document_provided.student_education_level_id:
            db_student_education_level = (
                db.query(StudentEducationLevelModel)
                .filter(StudentEducationLevelModel.id == db_student_document_provided.student_education_level_id)
                .first()
            )
            db_student_education_level.status=student_document_provided.status
            db.commit()
            db.refresh(db_student_education_level)

        # Send a notification to the student
        title = "Document Validation"

        if db_student_document_provided.status == Status.valid:
            message = f"“{db_student_document_provided.document_provide.name}” document is validated"
        else:
            message = f"“{db_student_document_provided.document_provide.name}” document is invalidated"
            
        notification_title = "document_validation_title"
        notification_message = ("document_validated_message" if db_student_document_provided.status == Status.valid 
                                else "document_invalidated_message")
        variables = { "document_name": db_student_document_provided.document_provide.name}

        # Query the student based on the student ID
        student = (
            db.query(StudentModel)
            .filter(StudentModel.id == db_student_document_provided.student_id)
            .first()
        )

        notification_setting = (
            db.query(NotificationSettingModel)
            .filter(NotificationSettingModel.name == "Document Validation")
            .first()
        )

        if notification_setting:
            if notification_setting.default_enable_push:
                # Create in-app notification
                notification = NotificationModel(
                    title=notification_title,
                    message=notification_message,
                    variables=variables,
                    sent_at=func.now(),
                )
                db.add(notification)  # Add the notification to the database session
                db.commit()  # Commit the transaction to save the notification
                db.refresh(
                    notification
                )  # Refresh the notification instance to update it with the generated ID

                # Create a student notification linking the student and notification
                student_notification = StudentNotificationModel(
                    student_id=student.id, notification_id=notification.id
                )
                db.add(
                    student_notification
                )  # Add the student notification to the session
                db.commit()
            if notification_setting.default_enable_email:
                # send mail to student for send notification
                send_email(student.email, title, message)

            if notification_setting.default_enable_sms:
                # send sms to student for send notification
                send_sms(student.phone, message)

        return db_student_document_provided
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def add_rejection_reason_by_id(
    db: Session,
    student_document_provided_id: int,
    rejection_reason_id: int,
):
    """Add a rejection reason to a student document provided by ID.

    This sets the rejection_reason_id on the document without changing its status.
    The status change should be done in a separate step."""

    try:
        # Get the document
        db_student_document_provided = (
            db.query(StudentDocumentProvidedModel)
            .filter(StudentDocumentProvidedModel.id == student_document_provided_id)
            .first()
        )

        if not db_student_document_provided:
            raise HTTPException(
                status_code=404, detail="Student Document Provided not found"
            )

        # Update the rejection reason ID
        db_student_document_provided.rejection_reason_id = rejection_reason_id

        # Commit changes
        db.commit()
        db.refresh(db_student_document_provided)

        return db_student_document_provided
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def preview_student_document_provided(db: Session, student_document_provided_id: int):
    """Generates a preview data for a student document provided."""
    try:
        # Retrieve the document from the database
        db_student_document_provided = (
            db.query(StudentDocumentProvidedModel)
            .filter(StudentDocumentProvidedModel.id == student_document_provided_id)
            .first()
        )

        if db_student_document_provided is None:
            raise HTTPException(
                status_code=404, detail="Student Document Provided not found"
            )

        # Check if the file exists
        if not os.path.exists(db_student_document_provided.file_path):
            raise HTTPException(status_code=404, detail="File not found")

        # Determine file type based on extension
        file_extension = db_student_document_provided.filename.split(".")[-1].lower()
        file_type = "pdf" if file_extension == "pdf" else "image"

        # For the preview URL, we'll use the download endpoint instead of a static URL
        # This lets us reuse existing functionality without new static file configuration
        preview_url = f"/api/v1/student_documents_provided/download/{student_document_provided_id}"

        # Return preview data
        return {
            "url": preview_url,
            "file_type": file_type,
            "filename": db_student_document_provided.filename,
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


def accept_document(
    db: Session,
    student_document_provided_id: int,
    accepted_by_id: int,
    send_notification: bool,
):
    try:
        student_document_provided = db.query(StudentDocumentProvidedModel).filter(
            StudentDocumentProvidedModel.id == student_document_provided_id
        ).first()
        
        if student_document_provided is None:
            raise HTTPException(status_code=404, detail="Student Document Provided not found")
        
        if student_document_provided.status == Status.invalid:
            raise HTTPException(status_code=400, detail="Student Document Provided is already invalid")
            
        if student_document_provided.status == Status.valid:
            raise HTTPException(status_code=400, detail="Student Document Provided is already valid")
        
        student_document_provided.status = Status.valid
        student_document_provided.validated_by_id = accepted_by_id
        db_student = student_document_provided.student

        replacements = {
            "first_name": db_student.first_name,
            "last_name": db_student.last_name,
            "document_name": student_document_provided.document_provide.name
        }
        
        if send_notification:
            (subject, body) = TemplateLetterUtil.get_letter(db, TemplateEnum.ACCEPT_DOCUMENT_STUDENT, TemplateLetterType.EMAIL, replacements)
            # Fallback to default French HTML message if no template is defined
            if not subject or not body:
                subject = "Validation de votre document"
                doc_name = replacements.get("document_name")
                # Convert enum/value to string
                doc_name_str = getattr(doc_name, 'value', None) or str(doc_name or '')
                body = f"""
                <h2>Validation de votre document</h2>
                <p>Bonjour {replacements.get('first_name', '')} {replacements.get('last_name', '')},</p>
                <p>Votre document a été validé :</p>
                <p><strong>Document :</strong> {doc_name_str}</p>
                <p>Merci pour votre collaboration.</p>
                """
            
            # Create an in-app notification for the student
            notif_payload = notification_schemas.NotificationCreate(
                title=subject,
                message=subject,  # Keep message concise to respect 500-char limit
                notification_type=NotificationType.student,
                student_ids=[db_student.id],
            )
            create_notification(db, notif_payload, student_ids=[db_student.id], current_user=None)
            
            send_email(db_student.email, subject, body, content_type='html')
        
        db.commit()
        db.refresh(student_document_provided)
        
        return student_document_provided
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

def accept_education_level(
    db: Session,
    student_education_level_id: int,
    accepted_by_id: int,
    send_notification: bool,
):
    """
    Accepts a student education level and all its associated documents.
    
    Args:
        db: Database session
        student_education_level_id: ID of the education level to accept
        accepted_by_id: ID of the user who accepts the education level
        send_notification: Whether to send a notification email to the student
        
    Returns:
        The updated education level
    """
    try:
        # Get the student education level
        db_student_education_level = (
            db.query(StudentEducationLevelModel)
            .filter(StudentEducationLevelModel.id == student_education_level_id)
            .first()
        )

        if db_student_education_level is None:
            raise HTTPException(
                status_code=404, detail="Student Education Level not found"
            )
            
        if db_student_education_level.status == Status.invalid:
            raise HTTPException(
                status_code=400, detail="Student Education Level is already invalid"
            )
            
        if db_student_education_level.status == Status.valid:
            raise HTTPException(
                status_code=400, detail="Student Education Level is already valid"
            )
        
        # Update the status of the education level to valid
        db_student_education_level.status = Status.valid
        db_student_education_level.validated_by_id = accepted_by_id
        
        # Get the student associated with this education level
        db_student = db_student_education_level.student
        
        # Get all documents associated with this education level
        db_documents = (
            db.query(StudentDocumentProvidedModel)
            .filter(StudentDocumentProvidedModel.student_education_level_id == student_education_level_id)
            .all()
        )
        document_names = ''
        # Update all associated documents
        for document in db_documents:
            if document.status == Status.pending:
                document.status = Status.valid
                document.validated_by_id = accepted_by_id
                document_names += document.document_provide.name + ', '
        
        # Prepare replacements for the email template
        replacements = {
            "first_name": db_student.first_name,
            "last_name": db_student.last_name,
            "document_name": document_names
        }
        
        # Send notification if requested
        if send_notification:
            (subject, body) = TemplateLetterUtil.get_letter(
                db, 
                TemplateEnum.ACCEPT_DOCUMENT_STUDENT, 
                TemplateLetterType.EMAIL, 
                replacements
            )
            # Fallback to default French HTML message if no template is defined
            if not subject or not body:
                subject = "Validation de vos documents"
                doc_names = replacements.get("document_name")
                if isinstance(doc_names, list):
                    items = ''.join([f"<li>{name}</li>" for name in doc_names])
                    doc_list_html = f"<ul>{items}</ul>"
                else:
                    doc_list_html = f"<p><strong>Document :</strong> {doc_names or ''}</p>"

                body = f"""
                <h2>Validation de vos documents</h2>
                <p>Bonjour {replacements.get('first_name', '')} {replacements.get('last_name', '')},</p>
                <p>Les documents suivants ont été validés :</p>
                {doc_list_html}
                <p>Merci pour votre collaboration.</p>
                """
             
            # Create an in-app notification for the student
            notif_payload = notification_schemas.NotificationCreate(
                title=subject,
                message=subject,
                notification_type=NotificationType.student,
                student_ids=[db_student.id],
            )
            create_notification(db, notif_payload, student_ids=[db_student.id], current_user=None)
            
            send_email(db_student.email, subject, body, content_type='html')

        # Commit changes
        db.commit()
        db.refresh(db_student_education_level)
        
        # Reload updated documents for return
        db_documents_updated = (
            db.query(StudentDocumentProvidedModel)
            .filter(StudentDocumentProvidedModel.student_education_level_id == student_education_level_id)
            .all()
        )
        
        # Attach updated documents to the education level
        setattr(db_student_education_level, 'documents', db_documents_updated)
        
        return db_student_education_level
        
    except HTTPException as e:
        db.rollback()  # Rollback on exception
        raise e
    except Exception as e:
        db.rollback()  # Rollback on exception
        raise HTTPException(status_code=400, detail=str(e))

def reject_document(
    db: Session,
    rejected_by_id: int,
    student_document_provided_id: int,
    reject_document: student_document_provided_schemas.RejectDocument,
):
    try:
        raison_text = None
        # Get the student document provided
        db_student_document_provided = (
            db.query(StudentDocumentProvidedModel)
            .filter(StudentDocumentProvidedModel.id == student_document_provided_id)
            .first()
        )

        if db_student_document_provided is None:
            raise HTTPException(
                status_code=404, detail="Student Document Provided not found"
            )
            
        if db_student_document_provided.status == Status.invalid:
            raise HTTPException(
                status_code=400, detail="Student Document Provided is already invalid"
            )
            
        if db_student_document_provided.status == Status.valid:
            raise HTTPException(
                status_code=400, detail="Student Document Provided is already valid"
            )
        
        # Check if a reason was provided
        if reject_document.reason.reason_id is None and not reject_document.reason.custom_reason:
            raise HTTPException(
                status_code=400, detail="Reason is required"
            )
        
        # Handle custom reason
        if reject_document.reason.custom_reason and reject_document.reason.custom_reason_text:
            # Create a new motif record
            db_motif = MotifModel(
                name=reject_document.reason.custom_reason_text,
            )
            db.add(db_motif)
            db.flush()  # Flush to get the ID without committing transaction
            
            # Assign the new motif ID to the document
            db_student_document_provided.rejection_reason_id = db_motif.id
            raison_text = reject_document.reason.custom_reason_text
        # Handle existing reason
        elif reject_document.reason.reason_id is not None:
            db_motif = db.query(MotifModel).filter(MotifModel.id == reject_document.reason.reason_id).first()
            if not db_motif:
                raise HTTPException(
                    status_code=404, detail="Motif not found"
                )
            db_student_document_provided.rejection_reason_id = reject_document.reason.reason_id
            raison_text = db_motif.name

        # Update the status to invalid
        db_student_document_provided.status = Status.invalid
        db_student_document_provided.validated_by_id = rejected_by_id
        db_student = db_student_document_provided.student
        
        replacements = {
            "first_name": db_student.first_name,
            "last_name": db_student.last_name,
            "reason": raison_text if raison_text else "",
            "document_name": db_student_document_provided.document_type
        }
        if reject_document.send_notification:
            (subject, body) = TemplateLetterUtil.get_letter(db, TemplateEnum.REJECT_DOCUMENT_STUDENT, TemplateLetterType.EMAIL, replacements)
            # Fallback to default French HTML message if no template is defined
            if not subject or not body:
                subject = "Document refusé"
                doc_name = replacements.get("document_name")
                doc_name_str = getattr(doc_name, 'value', None) or str(doc_name or '')
                reason = replacements.get('reason', '')
                body = f"""
                <h2>Document refusé</h2>
                <p>Bonjour {replacements.get('first_name', '')} {replacements.get('last_name', '')},</p>
                <p>Votre document a été refusé :</p>
                <p><strong>Document :</strong> {doc_name_str}</p>
                {f"<p><strong>Motif :</strong> {reason}</p>" if reason else ''}
                <p>Merci de procéder aux corrections nécessaires puis de soumettre à nouveau.</p>
                """


            # Create an in-app notification for the student
            notif_payload = notification_schemas.NotificationCreate(
                title=subject,
                message=subject,
                notification_type=NotificationType.student,
                student_ids=[db_student.id],
            )
            create_notification(db, notif_payload, student_ids=[db_student.id], current_user=None)
            
            send_email(db_student.email, subject, body, content_type='html')

        # Commit changes
        db.commit()
        db.refresh(db_student_document_provided)
        return db_student_document_provided
    except HTTPException as e:
        db.rollback()  # Roll back on exception
        raise e
    except Exception as e:
        db.rollback()  # Roll back on exception
        raise HTTPException(status_code=400, detail=str(e))
    
    
def reject_education_level(
    db: Session,
    rejected_by_id: int,
    student_education_level_id: int,
    reject_reason: student_document_provided_schemas.RejectEducationLevel,
):
    """
    Rejette un niveau d'éducation étudiant et tous ses documents associés.
    
    Args:
        db: Session de base de données
        rejected_by_id: ID de l'utilisateur qui rejette le niveau d'éducation
        student_education_level_id: ID du niveau d'éducation à rejeter
        reject_reason: Schéma contenant la raison du rejet et les options de notification
        
    Returns:
        Le niveau d'éducation mis à jour
    """
    try:
        reason_text = None
        
        # Récupérer le niveau d'éducation étudiant
        db_student_education_level = (
            db.query(StudentEducationLevelModel)
            .filter(StudentEducationLevelModel.id == student_education_level_id)
            .first()
        )

        if db_student_education_level is None:
            raise HTTPException(
                status_code=404, detail="Student Education Level not found"
            )
            
        if db_student_education_level.status == Status.invalid:
            raise HTTPException(
                status_code=400, detail="Student Education Level is already invalid"
            )
            
        if db_student_education_level.status == Status.valid:
            raise HTTPException(
                status_code=400, detail="Student Education Level is already valid"
            )
        
        # Vérifier si une raison a été fournie
        if reject_reason.reason.reason_id is None and not reject_reason.reason.custom_reason:
            raise HTTPException(
                status_code=400, detail="Reason is required"
            )
        
        # Gérer la raison personnalisée
        if reject_reason.reason.custom_reason and reject_reason.reason.custom_reason_text:
            # Créer un nouveau motif
            db_motif = MotifModel(
                name=reject_reason.reason.custom_reason_text,
            )
            db.add(db_motif)
            db.flush()  # Flush pour obtenir l'ID sans valider la transaction
            
            # Assigner le nouveau motif au niveau d'éducation
            motif_id = db_motif.id
            reason_text = reject_reason.reason.custom_reason_text
        # Gérer une raison existante
        elif reject_reason.reason.reason_id is not None:
            db_motif = db.query(MotifModel).filter(MotifModel.id == reject_reason.reason.reason_id).first()
            if not db_motif:
                raise HTTPException(
                    status_code=404, detail="Motif not found"
                )
            motif_id = reject_reason.reason.reason_id
            reason_text = db_motif.name

        # Mettre à jour le statut du niveau d'éducation à invalid
        db_student_education_level.status = Status.invalid
        db_student_education_level.validated_by_id = rejected_by_id
        
        # Récupérer l'étudiant associé à ce niveau d'éducation
        db_student = db_student_education_level.student
        
        # Récupérer tous les documents associés à ce niveau d'éducation
        db_documents = (
            db.query(StudentDocumentProvidedModel)
            .filter(StudentDocumentProvidedModel.student_education_level_id == student_education_level_id)
            .all()
        )
        
        # Mettre à jour tous les documents associés
        for document in db_documents:
            if document.status == Status.pending:
                document.status = Status.invalid
                document.validated_by_id = rejected_by_id
                document.rejection_reason_id = motif_id
        
        # Préparer les remplacements pour le modèle d'email
        reason_text = f"{db_student_education_level.name} : {reason_text}"
        replacements = {
            "first_name": db_student.first_name,
            "last_name": db_student.last_name,
            "reason": reason_text if reason_text else "",
            "school_name": db_student_education_level.school if db_student_education_level.school else ""
        }
        
        # Envoyer une notification si demandé
        if reject_reason.send_notification:
            (subject, body) = TemplateLetterUtil.get_letter(
                db, 
                TemplateEnum.REJECT_DOCUMENT_STUDENT, 
                TemplateLetterType.EMAIL, 
                replacements
            )
            # Fallback français si aucun template défini
            if not subject or not body:
                subject = "Document(s) refusé(s)"
                doc_name = replacements.get("document_name")
                # Supporter liste ou simple valeur
                if isinstance(doc_name, list):
                    items = ''.join([f"<li>{(getattr(n, 'value', None) or str(n))}</li>" for n in doc_name])
                    docs_html = f"<ul>{items}</ul>"
                else:
                    doc_name_str = getattr(doc_name, 'value', None) or str(doc_name or '')
                    docs_html = f"<p><strong>Document :</strong> {doc_name_str}</p>"
                reason = replacements.get('reason', '')
                body = f"""
                <h2>Document(s) refusé(s)</h2>
                <p>Bonjour {replacements.get('first_name', '')} {replacements.get('last_name', '')},</p>
                <p>Le(s) document(s) suivant(s) a(ont) été refusé(s) :</p>
                {docs_html}
                {f"<p><strong>Motif :</strong> {reason}</p>" if reason else ''}
                <p>Merci d'apporter les corrections nécessaires puis de soumettre à nouveau.</p>
                """
                
            # Create an in-app notification for the student
            notif_payload = notification_schemas.NotificationCreate(
                title=subject,
                message=subject,
                notification_type=NotificationType.student,
                student_ids=[db_student.id],
            )
            create_notification(db, notif_payload, student_ids=[db_student.id], current_user=None)
            
            send_email(db_student.email, subject, body, content_type='html')

        # Valider les changements
        db.commit()
        db.refresh(db_student_education_level)
        
        # Recharger les documents pour le retour
        db_documents_updated = (
            db.query(StudentDocumentProvidedModel)
            .filter(StudentDocumentProvidedModel.student_education_level_id == student_education_level_id)
            .all()
        )
        
        # Attacher les documents mis à jour au niveau d'éducation
        setattr(db_student_education_level, 'documents', db_documents_updated)
        
        return db_student_education_level
        
    except HTTPException as e:
        db.rollback()  # Annuler en cas d'exception
        raise e
    except Exception as e:
        db.rollback()  # Annuler en cas d'exception
        raise HTTPException(status_code=400, detail=str(e))
    
def get_education_level_by_id_with_documents(
    db: Session,
    education_level_id: int
) -> StudentEducationLevelModel:
    """
    Récupère un niveau d'éducation étudiant spécifique avec tous ses documents associés.
    
    Args:
        db: Session de base de données SQLAlchemy
        education_level_id: ID du niveau d'éducation à récupérer
        
    Returns:
        Le niveau d'éducation avec tous ses documents associés
    """
    try:
        # Récupérer le niveau d'éducation par son ID
        edu_level = db.query(StudentEducationLevelModel).filter(
            StudentEducationLevelModel.id == education_level_id
        ).first()
        
        # Vérifier si le niveau d'éducation existe
        if not edu_level:
            raise HTTPException(
                status_code=404, 
                detail=f"Student Education Level with ID {education_level_id} not found"
            )
        
        # Récupérer tous les documents associés
        documents = db.query(StudentDocumentProvidedModel).filter(
            StudentDocumentProvidedModel.student_education_level_id == education_level_id
        ).all()
        
        # Attacher les documents au modèle du niveau d'éducation
        setattr(edu_level, 'documents', documents)
        
        return edu_level
        
    except HTTPException as e:
        raise e
    except Exception as e:
        print(e)
        db.rollback()  # Rollback en cas d'erreur
        raise HTTPException(status_code=400, detail=str(e))

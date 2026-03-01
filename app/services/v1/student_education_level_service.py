from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
from sqlalchemy import cast, String, or_, func, case
from fastapi import HTTPException
from app.models.v1.student_education_level import (
    StudentEducationLevel as StudentEducationLevelModel,
    Mention,
)
from app.models.v1.student_session import StudentSession as StudentSessionModel
from app.models.v1.education_level import EducationLevel as EducationLevelModel
from app.models.v1.student import Student as StudentModel
from app.models.v1.domain import Domain as DomainModel
from app.models.v1.country import Country as CountryModel
from app.models.v1.city import City as CityModel
from app.schemas.v1 import student_education_level as student_education_level_schemas
from app.models.v1.student_filiere import Status
from app.schemas.v1 import student as student_schemas
from typing import Optional
from datetime import datetime
from app.models.v1.document_to_provide import DocumentToProvide as DocumentToProvideModel
from app.models.v1.student_document_provided import (
    StudentDocumentProvided as StudentDocumentProvidedModel,
)

def create_student_education_level(
    db: Session,
    student_education_level: student_education_level_schemas.StudentEducationLevelInput,
    current_student: student_schemas.Student,
) -> StudentEducationLevelModel:

    # Creates a new student education level entry in the database.

    try:
        # # Validate references
        # student_session = db.query(StudentSessionModel).filter(StudentSessionModel.id == student_education_level.student_session_id).first()
        # if not student_session:
        #     raise HTTPException(status_code=404, detail="No valid Student found")

        education_level = (
            db.query(EducationLevelModel)
            .filter(
                EducationLevelModel.id == student_education_level.education_level_id
            )
            .first()
        )
        if not education_level:
            raise HTTPException(
                status_code=404, detail="No valid Education Level found"
            )

        domain = (
            db.query(DomainModel)
            .filter(DomainModel.id == student_education_level.domain_id)
            .first()
        )
        if not domain:
            raise HTTPException(status_code=404, detail="No valid Domain found")

        country = (
            db.query(CountryModel)
            .filter(CountryModel.id == student_education_level.country_id)
            .first()
        )
        if not country:
            raise HTTPException(status_code=404, detail="No valid Country found")

        city = (
            db.query(CityModel)
            .filter(CityModel.id == student_education_level.city_id)
            .first()
        )
        if not city:
            raise HTTPException(status_code=404, detail="No valid City found")

        if student_education_level.graduation_year and not (1900 <= student_education_level.graduation_year <= datetime.now().year):
            raise HTTPException(
                status_code=400,
                detail="Graduation year must be between 1900 and the current year.",
            )

        if (
            student_education_level.mark is None
            or student_education_level.total_marks is None
        ):
            mention = Mention.no_mention
        elif student_education_level.mark > student_education_level.total_marks:
            raise HTTPException(
                status_code=400, detail=f"Mark cannot exceed total marks."
            )
        else:
            mark = (
                student_education_level.mark / student_education_level.total_marks
            ) * 20

            if mark >= 10 and mark <= 12:
                mention = Mention.passable
            if mark >= 12 and mark <= 14:
                mention = Mention.Pretty_good
            if mark >= 14 and mark <= 16:
                mention = Mention.good
            if mark >= 16 and mark <= 18:
                mention = Mention.very_good
            if mark >= 18:
                mention = Mention.excellent

        # Create and add the new student education level record
        db_student_education_level = StudentEducationLevelModel(
            name=student_education_level.name,
            student_id=current_student.id,
            education_level_id=student_education_level.education_level_id,
            domain_id=student_education_level.domain_id,
            country_id=student_education_level.country_id,
            city_id=student_education_level.city_id,
            school=student_education_level.school,
            specialization=student_education_level.specialization,
            is_current=student_education_level.is_current,
            mention=mention,
            diploma_status=student_education_level.diploma_status,
            mark=student_education_level.mark,
            total_marks=student_education_level.total_marks,
            graduation_year=student_education_level.graduation_year,
        )

        db.add(db_student_education_level)
        db.commit()
        db.refresh(db_student_education_level)

        return db_student_education_level

    except HTTPException as e:
        raise e

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_student_education_levels(
    db: Session,
    search: str,
    skip: int,
    limit: int,
    current_student: Optional[student_schemas.User] = None,
):
    try:
        query = (
            db.query(StudentEducationLevelModel)
            .join(StudentEducationLevelModel.student)
            .join(StudentEducationLevelModel.education_level)
            .join(StudentEducationLevelModel.domain)
            .join(StudentEducationLevelModel.country)
            .join(StudentEducationLevelModel.city)
            .outerjoin(StudentEducationLevelModel.validated_by)
        )

        # Only filter by student_id if current_student is provided
        if current_student is not None:
            query = query.filter(
                StudentEducationLevelModel.student_id == current_student.id
            )

        if search:
            search_filter = or_(
                StudentEducationLevelModel.name.ilike(f"%{search}%"),
                StudentEducationLevelModel.school.ilike(f"%{search}%"),
                StudentEducationLevelModel.student.has(
                    or_(
                        StudentModel.first_name.ilike(f"%{search}%"),
                        StudentModel.last_name.ilike(f"%{search}%"),
                        func.concat(
                            StudentModel.first_name, " ", StudentModel.last_name
                        ).ilike(f"%{search}%"),
                        StudentModel.email.ilike(f"%{search}%"),
                        StudentModel.identity_number.ilike(f"%{search}%"),
                    )
                ),
                StudentEducationLevelModel.education_level.has(
                    EducationLevelModel.name.ilike(f"%{search}%")
                ),
                DomainModel.name.ilike(f"%{search}%"),
                cast(StudentEducationLevelModel.graduation_year, String).ilike(f"%{search}%"),
                cast(StudentEducationLevelModel.mark, String).ilike(f"%{search}%"),
                CountryModel.name.ilike(f"%{search}%"),
                CityModel.name.ilike(f"%{search}%"),
            )
            query = query.filter(search_filter)

        total = query.count()

        if skip:
            query = query.offset(skip)
        if limit:
            query = query.limit(limit)

        education_levels = query.all()
        
        results=[]
        for edu_level in education_levels:
            docs_query = db.query(StudentDocumentProvidedModel).filter(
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
            
            documents = docs_query.all()
            
           
            setattr(edu_level, 'documents', documents)
            results.append(edu_level)
            
        return results
    except HTTPException as e:
        raise e
    except Exception as e:
        print(f"Database error: {str(e)}")
        raise HTTPException(
            status_code=500, detail=f"Failed to fetch education levels: {str(e)}"
        )


def get_student_education_levels_by_student(
    db: Session, student_id: int, skip: int, limit: int
):
    """
    Retrieve a list of student education levels for a specific student session.

    Args:
        db (Session): The database session.
        student_id (int): The ID of the student.
        skip (int): Number of records to skip (for pagination).
        limit (int): Maximum number of records to return.

    Returns:
        List[StudentEducationLevelModel]: A list of student education levels.

    Raises:
        HTTPException: If a database error occurs.
    """
    try:

        query = db.query(StudentEducationLevelModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        student_education_levels = query.filter(
            StudentEducationLevelModel.student_id == student_id
        ).all()

        return student_education_levels
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_student_education_level(
    db: Session, student_education_level_id: int
) -> StudentEducationLevelModel:
    """
    Retrieve a specific student education level by its ID.

    Args:
        db (Session): The database session.
        student_education_level_id (int): The ID of the student education level.

    Returns:
        StudentEducationLevelModel: The student education level.

    Raises:
        HTTPException: If the student education level is not found or if a database error occurs.
    """
    try:
        db_student_education_level = (
            db.query(StudentEducationLevelModel)
            .filter(StudentEducationLevelModel.id == student_education_level_id)
            .first()
        )

        if db_student_education_level is None:
            raise HTTPException(
                status_code=404, detail="Student Education Level not found"
            )

        return db_student_education_level
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def update_student_education_level(
    db: Session,
    student_education_level_id: int,
    student_education_level: student_education_level_schemas.StudentEducationLevelInput,
    current_student: student_schemas.Student,
) -> StudentEducationLevelModel:
    """
    Update an existing student's education level.

    Args:
        db (Session): The database session.
        student_education_level_id (int): The ID of the student education level to update.
        student_education_level (StudentEducationLevelInput): The new data for the student education level.

    Returns:
        StudentEducationLevelModel: The updated student education level.

    Raises:
        HTTPException: If the student education level or any referenced entities are not found.
    """
    try:
        db_student_education_level = (
            db.query(StudentEducationLevelModel)
            .filter(StudentEducationLevelModel.id == student_education_level_id)
            .first()
        )

        if db_student_education_level is None:
            raise HTTPException(
                status_code=404, detail="Student Education Level not found"
            )

        # Validate referenced entities
        referenced_entities = {
            
            "education_level": db.query(EducationLevelModel)
            .filter(
                EducationLevelModel.id == student_education_level.education_level_id
            )
            .first(),
            "domain": db.query(DomainModel)
            .filter(DomainModel.id == student_education_level.domain_id)
            .first(),
            "country": db.query(CountryModel)
            .filter(CountryModel.id == student_education_level.country_id)
            .first(),
            "city": db.query(CityModel)
            .filter(CityModel.id == student_education_level.city_id)
            .first(),
        }

        # Check for missing references
        for name, entity in referenced_entities.items():
            if entity is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"No valid {name.replace('_', ' ').title()} found",
                )

        if student_education_level.graduation_year and not (1900 <= student_education_level.graduation_year <= datetime.now().year):
            raise HTTPException(
                status_code=400,
                detail="Graduation year must be between 1900 and the current year.",
            )

        if (
            student_education_level.mark is None
            or student_education_level.total_marks is None
        ):
            mention = Mention.no_mention
        elif student_education_level.mark > student_education_level.total_marks:
            raise HTTPException(
                status_code=400, detail=f"Mark cannot exceed total marks."
            )
        else:
            mark = (
                student_education_level.mark / student_education_level.total_marks
            ) * 20

            if mark >= 10 and mark <= 12:
                mention = Mention.passable
            if mark >= 12 and mark <= 14:
                mention = Mention.Pretty_good
            if mark >= 14 and mark <= 16:
                mention = Mention.good
            if mark >= 16 and mark <= 18:
                mention = Mention.very_good
            if mark >= 18:
                mention = Mention.excellent

        # Update the education level attributes
        db_student_education_level.name = student_education_level.name
        db_student_education_level.student_id = current_student.id
        db_student_education_level.education_level_id = (
            student_education_level.education_level_id
        )
        db_student_education_level.domain_id = student_education_level.domain_id
        db_student_education_level.country_id = student_education_level.country_id
        db_student_education_level.city_id = student_education_level.city_id
        db_student_education_level.school = student_education_level.school
        db_student_education_level.specialization = (
            student_education_level.specialization
        )
        db_student_education_level.is_current = student_education_level.is_current
        db_student_education_level.mention = mention
        db_student_education_level.diploma_status = (
            student_education_level.diploma_status
        )
        db_student_education_level.mark = student_education_level.mark
        db_student_education_level.total_marks = student_education_level.total_marks
        db_student_education_level.graduation_year = (
            student_education_level.graduation_year
        )

        db.commit()
        db.refresh(db_student_education_level)

        return db_student_education_level

    except HTTPException as e:
        raise e

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def delete_student_education_level(
    db: Session, student_education_level_id: int
) -> bool:
    """
    Delete a student education level by its ID.

    Args:
        db (Session): The database session.
        student_education_level_id (int): The ID of the student education level to delete.

    Returns:
        bool: True if the deletion was successful.

    Raises:
        HTTPException: If the student education level is not found.
    """
    try:
        student_education_level = (
            db.query(StudentEducationLevelModel)
            .filter_by(id=student_education_level_id)
            .first()
        )

        if student_education_level is None:
            raise HTTPException(
                status_code=404, detail="Student Education Level not found"
            )

        db.delete(student_education_level)
        db.commit()
        return True
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def change_status(
    db: Session,
    student_education_level_id: int,
    student_education_level: student_education_level_schemas.StudentEducationLevelStatusInput,
) -> StudentEducationLevelModel:
    """
    Change the status of a student education level.

    Args:
        db (Session): The database session.
        student_education_level_id (int): The ID of the student education level.
        student_education_level (StudentEducationLevelStatusInput): The new status data.

    Returns:
        StudentEducationLevelModel: The updated student education level.

    Raises:
        HTTPException: If the student education level is not found or if the status cannot be changed.
    """
    try:
        db_student_education_level = (
            db.query(StudentEducationLevelModel)
            .filter_by(id=student_education_level_id)
            .first()
        )

        if db_student_education_level is None:
            raise HTTPException(
                status_code=404, detail="Student Education Level not found"
            )

        if db_student_education_level.status != Status.pending:
            raise HTTPException(
                status_code=400, detail="Cannot change the status of this record"
            )

        db_student_education_level.status = student_education_level.status

        db.commit()
        db.refresh(db_student_education_level)
        return db_student_education_level
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_all_student_education_levels(db: Session, search: str, skip: int, limit: int):
    """
    Retrieve all student education levels with eager loading of student data.
    """
    try:

        # Start with the base query
        query = db.query(StudentEducationLevelModel)

        # Use joinedload to eagerly load all related entities
        query = (query.join(StudentEducationLevelModel.student)
            .join(StudentEducationLevelModel.education_level)
            .join(StudentEducationLevelModel.domain)
            .join(StudentEducationLevelModel.country)
            .join(StudentEducationLevelModel.city)
            .outerjoin(StudentEducationLevelModel.validated_by))

        # Add search filter if provided
        if search:
            query = query.filter(
                or_(
                    StudentModel.first_name.ilike(f"%{search}%"),
                    StudentModel.last_name.ilike(f"%{search}%"),
                    func.concat(
                        StudentModel.first_name, " ", StudentModel.last_name
                    ).ilike(f"%{search}%"),
                    StudentModel.email.ilike(f"%{search}%"),
                    StudentModel.identity_number.ilike(f"%{search}%"),
                    StudentEducationLevelModel.name.ilike(f"%{search}%"),
                    StudentEducationLevelModel.school.ilike(f"%{search}%"),
                    EducationLevelModel.name.ilike(f"%{search}%"),
                    DomainModel.name.ilike(f"%{search}%"),
                    cast(StudentEducationLevelModel.graduation_year, String).ilike(f"%{search}%"),
                    cast(StudentEducationLevelModel.mark, String).ilike(f"%{search}%"),
                    CountryModel.name.ilike(f"%{search}%"),
                    CityModel.name.ilike(f"%{search}%"),
                )
            )

        # Get total count before pagination (if needed for metadata)
        total = query.count()

        # Apply pagination
        if skip is not None and skip > 0:
            query = query.offset(skip)
        if limit is not None and limit > 0:
            query = query.limit(limit)

        # Execute query and return results
        education_levels = query.all()
        
        results=[]
        for edu_level in education_levels:
            docs_query = db.query(StudentDocumentProvidedModel).filter(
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
            
            documents = docs_query.all()
            
           
            setattr(edu_level, 'documents', documents)
            results.append(edu_level)
            
        return results
    except HTTPException as e:
        raise e
    except Exception as e:
        print(f"Error in get_all_student_education_levels: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


def get_or_create_document_type(db: Session, short_name: str, name: str = None, auto_create: bool = True):
    """
    Get an existing document type by short_name and optional name, or create a new one if not found.
    
    Only works with short_name values 'diploma' and 'grade_report'.
    """
    try:
        # Validate short_name
        if short_name not in ['diploma', 'grade_report']:
            print(f"Invalid short_name: {short_name}. Must be 'diploma' or 'grade_report'.")
            return None

        # Use provided name or default to formatted short_name
        display_name = name if name else short_name.replace('_', ' ').title()

        # Try to find existing document type
        existing_doc = db.query(DocumentToProvideModel).filter_by(short_name=short_name).first()
        if existing_doc:
            return existing_doc

        if auto_create:
            # Create a new document type
            new_doc = DocumentToProvideModel(
                name=display_name,
                short_name=short_name,
                copies_number=1,
                is_required=True
            )
            db.add(new_doc)
            db.commit()
            db.refresh(new_doc)
            print(f"Created new document type: {display_name} with short_name: {short_name}")
            return new_doc

        return None

    except Exception as e:
        db.rollback()
        print(f"Unexpected error in get_or_create_document_type: {str(e)}")
        return None

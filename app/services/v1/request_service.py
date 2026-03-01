from sqlalchemy.orm import Session
from fastapi import HTTPException,File, UploadFile
from app.models.v1.permissions_category import PermissionsCategoryEnum
from app.schemas.v1 import request as request_schemas
from app.schemas.v1 import user as user_schemas
from app.schemas.v1 import student as student_schemas
from app.schemas.v1 import school_site as school_site_schemas, student_filiere as student_filiere_schemas, filiere_school_site_session as filiere_school_site_session_schemas
from app.models.v1.request import (
    Request as RequestModel,
    RequestStatus,
    EntityType,
    RequestType,
)
from app.models.v1.country import Country as CountryModel
from app.models.v1.city import City as CityModel
from app.models.v1.school_site import SchoolSite as SchoolSiteModel
from app.models.v1.student_filiere import StudentFiliere as StudentFiliereModel
from app.models.v1.diploma_type import DiplomaType as DiplomaTypeModel
import json
from datetime import datetime
from app.utils.helpers import user_has_role
import os
import uuid
import shutil
from app.utils.config import settings
from typing import Any, Dict


def create_request(
    db: Session, request: request_schemas.RequestInput, current_user: user_schemas.User
):

    # try:
    #     request_data = json.loads(request.data)  # Convertir le JSON en dictionnaire
    # except json.JSONDecodeError:
    #     raise HTTPException(status_code=400, detail="Invalid JSON format in request data")

    if request.entity_type == EntityType.SCHOOL_SITE and (
        request.request_type == RequestType.ADD
        or request.request_type == RequestType.UPDATE
    ):

        try:
            school_site_data = school_site_schemas.SchoolSiteInput(
                **request.data
            )  # Validate using Pydantic
        except ValueError as e:
            raise HTTPException(status_code=400, detail=e.errors())

        # Ensure filiere_ids contains valid integers
        if school_site_data.filiere_ids and not all(
            isinstance(f_id, int) and f_id > 0 for f_id in school_site_data.filiere_ids
        ):
            raise HTTPException(
                status_code=400,
                detail="Invalid filiere_ids. Must be a list of positive integers.",
            )

        country_id = school_site_data.country_id
        city_id = school_site_data.city_id

        # Check if the provided country exists
        country = db.query(CountryModel).filter(CountryModel.id == country_id).first()

        # Check if the provided city exists and is part of the given country
        city = (
            db.query(CityModel)
            .filter(CityModel.id == city_id, CityModel.country_id == country_id)
            .first()
        )

        if not country:
            raise HTTPException(status_code=404, detail="No valid country found")

        if not city:
            raise HTTPException(
                status_code=404, detail="No valid city found for the given country"
            )

    if (
        request.entity_type == EntityType.SCHOOL_SITE
        and request.request_type == RequestType.DELETE
    ):
        if not db.query(SchoolSiteModel).filter_by(id=request.entity_id).first():
            raise HTTPException(status_code=404, detail="School site not found")
        
    if (
        request.entity_type == EntityType.REGISTRATION_REQUEST and request.entity_id
    ):
        if not db.query(StudentFiliereModel).filter_by(id=request.entity_id).first():
            raise HTTPException(status_code=404, detail="Registration Request not found")
        
        
        
        if request.request_type==RequestType.REJECT:
            student_filiere_data = student_filiere_schemas.StudentFiliereStatusInput(
                **request.data
            )
            if (
                not student_filiere_data.rejection_reason and not student_filiere_data.motif_id
            ):  # Check if rejection reason is missing
                raise HTTPException(
                    status_code=404, detail="Please provide either a reason for rejection or a motif"
                )  # Raise an error if missing
        
        if request.request_type==RequestType.REJECTED_REGISTRATION:
            student_filiere_data = student_filiere_schemas.StudentFiliereStatusInput(
                **request.data
            )
            if (
                not student_filiere_data.rejection_reason and not student_filiere_data.motif_id
            ):  # Check if invalidation reason is missing
                raise HTTPException(
                    status_code=404, detail="Please enter the reason for rejection of registration"
                )  # Raise an error if missing       
        
    if request.entity_type == EntityType.FILIERE and request.request_type == RequestType.UPDATE:

        try:
            filiere_school_site_data = (
                filiere_school_site_session_schemas.FiliereSchoolSiteSessionUpdate(**request.data)
            )
        except ValueError as e:
            raise HTTPException(status_code=400, detail=e.errors())

        # Ensure filiere_ids contains valid integers
        if filiere_school_site_data.access_condition_ids and not all(
            isinstance(a_id, int) and a_id > 0 for a_id in filiere_school_site_data.access_condition_ids
        ):
            raise HTTPException(
                status_code=400,
                detail="Invalid access_condition_ids. Must be a list of positive integers.",
            )

        diploma_type_id = filiere_school_site_data.diploma_type_id

        # Check if the provided diploma type exists
        diploma_type = db.query(DiplomaTypeModel).filter(DiplomaTypeModel.id == diploma_type_id).first()

        
        if not diploma_type:
            raise HTTPException(status_code=404, detail="No valid diploma type found")

        
     

    # Create the request
    new_request = RequestModel(
        entity_type=request.entity_type,
        request_type=request.request_type,
        status=RequestStatus.PENDING,
        entity_id=None if request.request_type == "ADD" else request.entity_id,
        data=request.data,  # Store raw JSON data
        created_by_id=current_user.id,
        created_at=datetime.utcnow(),
    )
    db.add(new_request)
    db.commit()
    db.refresh(new_request)
    return new_request



def create_request_by_student(
    db: Session, request: request_schemas.RequestInput, current_student: student_schemas.Student
):

    
    if (
        request.entity_type == EntityType.REGISTRATION_REQUEST and request.entity_id
    ):
        if not db.query(StudentFiliereModel).filter_by(id=request.entity_id).first():
            raise HTTPException(status_code=404, detail="Registration Request not found")

    # Create the request
    new_request = RequestModel(
        entity_type=request.entity_type,
        request_type=request.request_type,
        status=RequestStatus.PENDING,
        entity_id=None if request.request_type == "ADD" else request.entity_id,
        data=request.data,  # Store raw JSON data
        created_by_student_id =current_student.id,
        created_at=datetime.utcnow(),
    )
    db.add(new_request)
    db.commit()
    db.refresh(new_request)
    return new_request



def upload_file(
    db: Session,current_user: user_schemas.User, entity_type: EntityType, entity_id: int,data:str, file: UploadFile = File(...)
):

    if entity_type == EntityType.SCHOOL_SITE:

        # Check if the school site exists
        school_site = db.query(SchoolSiteModel).filter(SchoolSiteModel.id == entity_id).first()

        if not school_site:
            raise HTTPException(status_code=404, detail="No valid School site found")

        # Step 1: Create the upload directory if it doesn't exist
        if not os.path.exists(settings.UPLOAD_DIRECTORY):
            os.makedirs(settings.UPLOAD_DIRECTORY)

        # Step 2: Save the uploaded file to disk
        if file:
            # Generate a unique filename using UUID
            file_extension = file.filename.split(".")[-1]  # Get file extension
            unique_filename = (
                f"{uuid.uuid4()}.{file_extension}"  # Create unique filename
            )

            file_location = f"{settings.UPLOAD_DIRECTORY}/{unique_filename}"  # Full path with unique name

            # Save the file to disk
            with open(file_location, "wb+") as file_object:
                shutil.copyfileobj(file.file, file_object)

            # Update the school site record with the new logo location
            #school_site.signature = unique_filename
            
             # Créer un dictionnaire pour stocker les mises à jour
             
        # Convertir `data` (string) en dictionnaire Python
        parsed_data: Dict[str, Any] = json.loads(data)

        parsed_data["signature"] = unique_filename

    # Create the request
    new_request = RequestModel(
        entity_type=entity_type,
        request_type=RequestType.UPDATE,
        status=RequestStatus.PENDING,
        entity_id=entity_id,
        data=parsed_data,
        created_by_id=current_user.id,
        created_at=datetime.utcnow(),
    )
    db.add(new_request)
    db.commit()
    db.refresh(new_request)

    return new_request


def get_requests(
    db: Session,
    searchRequest: request_schemas.SearchRequestsInput,
    current_user: user_schemas.User,
):

    query = db.query(RequestModel)

    if searchRequest.entity_type:
        query = query.filter(RequestModel.entity_type == searchRequest.entity_type)

    if searchRequest.request_type:
        query = query.filter(RequestModel.request_type == searchRequest.request_type)
    
    if searchRequest.status:
        query = query.filter(RequestModel.status == searchRequest.status)

    if current_user:
        if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
            query = query.filter(RequestModel.created_by_id == current_user.id)

    requests = query.order_by(RequestModel.created_at.desc()).all()
    return requests

def get_student_requests(
    db: Session,
    searchRequest: request_schemas.SearchRequestsInput,
    current_student: student_schemas.Student,
):

    query = db.query(RequestModel)

    if searchRequest.entity_type:
        query = query.filter(RequestModel.entity_type == searchRequest.entity_type)

    if searchRequest.request_type:
        query = query.filter(RequestModel.request_type == searchRequest.request_type)
        
    if searchRequest.status:
        query = query.filter(RequestModel.status == searchRequest.status)

    if current_student:
        query = query.filter(RequestModel.created_by_student_id == current_student.id)

    requests = query.order_by(RequestModel.created_at.desc()).all()
    return requests


def delete_request(db: Session, request_id: int):

    try:
        db_request = db.query(RequestModel).filter_by(id=request_id).first()
        if db_request is None:
            raise HTTPException(status_code=404, detail="Request not found")

        db.delete(db_request)  # Delete the request
        db.commit()  # Commit the deletion
        return True
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error
        raise HTTPException(status_code=400, detail=str(e))
    
def get_request(
    db: Session,
    request_id: int,
):

    request = db.query(RequestModel).filter(RequestModel.id == request_id).first()

    return request

def change_request_status(
    db: Session,request_id:int, validRequestInput: request_schemas.ValidRequestInput, current_user: user_schemas.User
):

    
    db_request = db.query(RequestModel).filter_by(id=request_id).first()
    
    if db_request is None:
        raise HTTPException(status_code=404, detail="Request not found")
    
    # Check if the new status is 'rejected'
    if validRequestInput.status == RequestStatus.REJECTED:
        # Ensure that at least one of rejectionn_reason or motif_id is provided
        if not validRequestInput.rejection_reason and not validRequestInput.motif_id:
            raise HTTPException(
                status_code=400, 
                detail="Please provide either a reason for rejection"
            )  # Raise an error if neither is provided
   
            
    # change Status of request
    db_request.status = validRequestInput.status
    db_request.motif_id = validRequestInput.motif_id
    db_request.rejection_reason = validRequestInput.rejection_reason
    db_request.validated_by_id = current_user.id
    db_request.validated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_request)
    return db_request

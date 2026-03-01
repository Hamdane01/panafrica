from fastapi import HTTPException, UploadFile,Form , File
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.schemas.v1 import student_response as student_response_schemas, student as student_schemas
from app.models.v1.information_request import InformationRequestStatus,InformationRequestType, InformationRequest as InformationRequestModel
from app.models.v1.student_response import StudentResponse as StudentResponseModel
from typing import Optional
from app.utils.config import settings
import shutil
import uuid
import os



def submit_student_response(
    db: Session,
    current_student: student_schemas.Student,
    information_request_id: int = Form(..., gt=0, description="The information request ID must be a positive integer."),
    response_text: Optional[str] = Form(None, min_length=5, max_length=1000, description="The response text must be between 5 and 1000 characters."),
    file: Optional[UploadFile] = File(None)
):
    """
    Handles the submission of a student's response to an information request.

    **Parameters:**
    - **db** (Session, required): Database session.
    - **current_student** (Student, required): The currently authenticated student.
    - **information_request_id** (int, required): The ID of the information request (must be positive).
    - **response_text** (str, optional): The response text (Required for 'Information' requests, must be between 5 and 1000 characters).
    - **file** (UploadFile, optional): A file attachment (Required for 'Document' requests).

    **Returns:**
    - A `StudentResponseModel` object containing the submitted response.

    **Raises:**
    - `404 Not Found` if the information request does not exist.
    - `400 Bad Request` if a required response text or file is missing.
    """

    #  Check if the information request exists
    information_request = db.query(InformationRequestModel).filter(InformationRequestModel.id == information_request_id).first()
    if not information_request:
        raise HTTPException(status_code=404, detail="Information Request Not Found")
    
    if information_request.status != InformationRequestStatus.RESPONDED and information_request.status != InformationRequestStatus.PENDING:
        raise HTTPException(status_code=400, detail="Cannot Submit this Response")

    #  Retrieve existing response if it exists
    student_response = db.query(StudentResponseModel).filter(
        StudentResponseModel.information_request_id == information_request_id
    ).first()

    #  If request type is 'Information', ensure response_text is provided
    if information_request.type == InformationRequestType.INFORMATION:
        if not response_text:
            raise HTTPException(status_code=400, detail="A response text is required for an 'Information' type request.")

        if not student_response:
            student_response = StudentResponseModel(
                information_request_id=information_request_id, 
                response_text=response_text,
                student_id=current_student.id
            )
            db.add(student_response)
        else:
            student_response.response_text = response_text

    # If request type is 'Document', ensure a file is provided
    else:
        if not file:
            raise HTTPException(status_code=400, detail="A file is required for a 'Document' type request.")

        #  Generate a unique filename
        file_extension = file.filename.split(".")[-1]
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        file_location = f"{settings.UPLOAD_DIRECTORY}/{unique_filename}"

        #  Save the file
        with open(file_location, "wb+") as file_object:
            shutil.copyfileobj(file.file, file_object)

        if not student_response:
            student_response = StudentResponseModel(
                information_request_id=information_request_id, 
                document_url=unique_filename,
                student_id=current_student.id
            )
            db.add(student_response)
        else:
            student_response.document_url = unique_filename

    #  Update request status to RESPONDED
    information_request.status = InformationRequestStatus.RESPONDED
    db.commit()
    db.refresh(student_response)
    
    information_requests = db.query(InformationRequestModel).filter(InformationRequestModel.student_filiere_id == information_request.student_filiere_id).all()


    return information_requests

def get_student_responses_by_information_request(db: Session, information_request_id: int):
    """
    Retrieves all student responses for a given information request.
    
    Parameters:
    - db (Session): The database session.
    - information_request_id (int): The ID of the information request.
    
    Returns:
    - List[StudentResponse]: A list of student responses.
    """
    responses = db.query(StudentResponseModel).filter(StudentResponseModel.information_request_id == information_request_id).all()
    return responses

def get_student_response(db: Session, student_response_id: int):
    """
    Retrieves a single student response by ID.
    
    Parameters:
    - db (Session): The database session.
    - student_response_id (int): The ID of the student response.
    
    Returns:
    - StudentResponse: The student response object.
    """
    student_response = db.query(StudentResponseModel).filter(StudentResponseModel.id == student_response_id).first()
    if not student_response:
        raise HTTPException(status_code=404, detail="Response Not Found")
    return student_response

def update_student_response(db: Session, student_response_id: int, response_data: student_response_schemas.StudentResponseInput):
    """
    Updates an existing student response.
    
    Parameters:
    - db (Session): The database session.
    - student_response_id (int): The ID of the student response to update.
    - response_data (StudentResponseInput): The updated response data.
    
    Returns:
    - StudentResponse: The updated student response.
    """
    student_response = db.query(StudentResponseModel).filter(StudentResponseModel.id == student_response_id).first()
    if not student_response:
        raise HTTPException(status_code=404, detail="Response Not Found")
    
    information_request = db.query(InformationRequestModel).filter(InformationRequestModel.id == student_response.information_request_id).first()
    if information_request.status != InformationRequestStatus.RESPONDED:
        raise HTTPException(status_code=400, detail="Cannot update this Response")

    student_response.document_url = response_data.document_url
    student_response.response_text = response_data.response_text
    db.commit()
    db.refresh(student_response)
    return student_response

def delete_student_response(db: Session, student_response_id: int):
    """
    Deletes a student response by ID.
    
    Parameters:
    - db (Session): The database session.
    - student_response_id (int): The ID of the student response to delete.
    
    Returns:
    - bool: True if deletion was successful.
    """
    student_response = db.query(StudentResponseModel).filter(StudentResponseModel.id == student_response_id).first()
    if not student_response:
        raise HTTPException(status_code=404, detail="Response Not Found")
    
    information_request = db.query(InformationRequestModel).filter(InformationRequestModel.id == student_response.information_request_id).first()
    if information_request.status != InformationRequestStatus.RESPONDED:
        raise HTTPException(status_code=400, detail="Cannot remove this Response")
    
    information_request.status=InformationRequestStatus.PENDING

    db.delete(student_response)
    db.commit()
    information_requests = db.query(InformationRequestModel).filter(InformationRequestModel.student_filiere_id == information_request.student_filiere_id).all()
    return information_requests



def download_student_response(db: Session, student_response_id: int):


    try:
        db_student_response = (
            db.query(StudentResponseModel)
            .filter(StudentResponseModel.id == student_response_id)
            .first()
        )

        if db_student_response is None:
            raise HTTPException(
                status_code=404, detail="Response not found"
            )

        # Check if the file exists
        if not os.path.exists(f"{settings.UPLOAD_DIRECTORY}/{db_student_response.document_url}"):
            raise HTTPException(status_code=404, detail="File not found")

        # Include Content-Disposition header for download
        headers = {
            "Content-Disposition": f'attachment; filename="{db_student_response.document_url}"'
        }

        # Return the file as a response for download
        return FileResponse(
           f"{settings.UPLOAD_DIRECTORY}/{db_student_response.document_url}",
            media_type="application/octet-stream",
            filename=db_student_response.document_url,
            headers=headers,
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback in case of an error
        raise HTTPException(status_code=400, detail=str(e))
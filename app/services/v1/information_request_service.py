from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models.v1.information_request import InformationRequestStatus, InformationRequest as InformationRequestModel
from app.models.v1.student_filiere import ApplicationStatus, StudentFiliere as StudentFiliereModel
from app.schemas.v1 import information_request as information_request_schemas
from app.models.v1.student_response import StudentResponse as StudentResponseModel
from typing import Optional


def create_information_request(db: Session, request_data: information_request_schemas.InformationRequestInput):
    """
    Creates a new information request for a student filiere.
    
    Args:
        db (Session): Database session.
        request_data (InformationRequestInput): Input schema for the information request.
    
    Raises:
        HTTPException: If the registration request is not found or already validated.
    
    Returns:
        InformationRequestModel: The created information request.
    """
    registration_request = db.query(StudentFiliereModel).filter(StudentFiliereModel.id == request_data.student_filiere_id).first()
    if not registration_request:
        raise HTTPException(status_code=404, detail="Registration Request Not Found")
    
    
    if registration_request.status != ApplicationStatus.validated and registration_request.status != ApplicationStatus.awaiting_information:
        raise HTTPException(status_code=400, detail="Registration Request is already validated")
        
    registration_request.status = ApplicationStatus.awaiting_information  # Fixed assignment
    db.commit()
    
    new_request = InformationRequestModel(**request_data.dict())
    db.add(new_request)
    db.commit()
    db.refresh(new_request)
    return new_request


def get_information_requests(db: Session, student_filiere_id: int, search:str, status:Optional[InformationRequestStatus]=None):
    """
    Retrieves all information requests associated with a given student filiere.
    
    Args:
        db (Session): Database session.
        student_filiere_id (int): ID of the student filiere.
    
    Returns:
        List[InformationRequestModel]: List of information requests.
    """
    query = db.query(InformationRequestModel)
    
    if search:
        query=query.filter(InformationRequestModel.request_text.ilike(f"%{search}%"))

    if status:
        query=query.filter(InformationRequestModel.status==status)
        
    if student_filiere_id:
        query=query.filter(InformationRequestModel.student_filiere_id==student_filiere_id)
    
    return query.all()


def get_information_request(db: Session, information_request_id: int):
    """
    Retrieves a specific information request by ID.
    
    Args:
        db (Session): Database session.
        information_request_id (int): ID of the information request.
    
    Raises:
        HTTPException: If the request is not found.
    
    Returns:
        InformationRequestModel: The requested information request.
    """
    information_request = db.query(InformationRequestModel).filter(InformationRequestModel.id == information_request_id).first()
    if not information_request:
        raise HTTPException(status_code=404, detail="Request Not Found")
    return information_request


def update_information_request_status(db: Session, information_request_id: int, new_status: InformationRequestStatus):
    """
    Updates the status of an existing information request.
    
    Args:
        db (Session): Database session.
        information_request_id (int): ID of the information request.
        new_status (InformationRequestStatus): New status to assign.
    
    Raises:
        HTTPException: If the request is not found.
    
    Returns:
        InformationRequestModel: The updated information request.
    """
    information_request = db.query(InformationRequestModel).filter(InformationRequestModel.id == information_request_id).first()
    if not information_request:
        raise HTTPException(status_code=404, detail="Request Not Found")
    
    registration_request = db.query(StudentFiliereModel).filter(StudentFiliereModel.id == information_request.student_filiere_id).first()
    if not registration_request:
        raise HTTPException(status_code=404, detail="Registration Request Not Found")
    
    
    if new_status == InformationRequestStatus.CLOSED:
        
        registration_request.status = ApplicationStatus.validated
        db.commit()

    information_request.status = new_status
    db.commit()
    db.refresh(information_request)
    return information_request


def update_information_request(db: Session, information_request_id: int, request_data: information_request_schemas.InformationRequestInput):
    """
    Updates an existing information request.
    
    Args:
        db (Session): Database session.
        information_request_id (int): ID of the information request.
        request_data (InformationRequestInput): Updated request data.
    
    Raises:
        HTTPException: If the request is not found or is in pending status.
    
    Returns:
        InformationRequestModel: The updated information request.
    """
    information_request = db.query(InformationRequestModel).filter(InformationRequestModel.id == information_request_id).first()
    if not information_request:
        raise HTTPException(status_code=404, detail="Request Not Found")
    
    registration_request = db.query(StudentFiliereModel).filter(StudentFiliereModel.id == information_request.student_filiere_id).first()
    if not registration_request:
        raise HTTPException(status_code=404, detail="Registration Request Not Found")
    
    if registration_request.status != ApplicationStatus.validated and registration_request.status != ApplicationStatus.awaiting_information:
        raise HTTPException(status_code=400, detail="Registration Request is already validated")
    
    if information_request.status != InformationRequestStatus.PENDING:
        raise HTTPException(status_code=400, detail="Cannot update this Request")

    information_request.type = request_data.type
    information_request.request_text = request_data.request_text
    db.commit()
    db.refresh(information_request)
    return information_request


def delete_information_request(db: Session, information_request_id: int):
    """
    Deletes an information request if it is not referenced in other records.
    
    Args:
        db (Session): Database session.
        information_request_id (int): ID of the information request to delete.
    
    Raises:
        HTTPException: If the request is not found, is pending, or is referenced in other records.
    
    Returns:
        bool: True if deletion is successful.
    """
    information_request = db.query(InformationRequestModel).filter(InformationRequestModel.id == information_request_id).first()
    if not information_request:
        raise HTTPException(status_code=404, detail="Request Not Found")
    
    if information_request.status != InformationRequestStatus.PENDING:
        raise HTTPException(status_code=400, detail="Cannot remove this Request")

    # Check if the request is referenced in another table
    is_referenced = db.query(StudentResponseModel).filter(StudentResponseModel.information_request_id == information_request.id).first()
    if is_referenced:
        raise HTTPException(status_code=400, detail="Request is referenced in other records and cannot be deleted")

    # Perform the deletion
    db.delete(information_request)
    db.commit()
    return True
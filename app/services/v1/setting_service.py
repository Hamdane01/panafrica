from sqlalchemy.orm import Session
from fastapi.responses import FileResponse
from app.models.v1.setting import Setting as SettingModel
from app.models.v1.session import Session as SessionModel
from app.schemas.v1 import setting as setting_schemas
from typing import List, Optional
from fastapi import HTTPException, File, UploadFile
from app.utils.config import settings
import os;
import uuid;
import shutil

# Function to create a setting
def create_setting(db: Session, setting: setting_schemas.SettingInput):

    #Creates a new setting if it doesn't already exist, and assigns it to a valid session.

    try:
        # Check if session exists
        if not db.query(SessionModel).filter(SessionModel.id == setting.session_id).first():
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Check if a setting already exists (assuming there's only one global setting)
        db_setting = db.query(SettingModel).first()
        if db_setting:
            raise HTTPException(status_code=404, detail="Setting already exists")

        # Create a new setting
        db_setting = SettingModel(
            company_name=setting.company_name,
            email=setting.email,
            phone=setting.phone,
            logo=setting.logo,
            session_id=setting.session_id,
            interview_required=setting.interview_required,
            maximum_request_number=setting.maximum_request_number,
            student_response_deadline=setting.student_response_deadline,
            institution_validation_deadline=setting.institution_validation_deadline
        )
        db.add(db_setting)
        db.commit()
        db.refresh(db_setting)
        return db_setting
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Function to retrieve the setting
def get_setting(db: Session):
    
    try:
        db_setting = db.query(SettingModel).first()
        if db_setting is None:
            raise HTTPException(status_code=404, detail="Setting not found")
        return db_setting
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Function to update the existing setting
def update_setting(db: Session, setting: setting_schemas.SettingInput):   
    
   # Updates the existing setting if it exists and is associated with a valid session.

    try:
        # Check if session exists
        if not db.query(SessionModel).filter(SessionModel.id == setting.session_id).first():
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Check if the setting exists
        db_setting = db.query(SettingModel).first()
        if not db_setting:
            raise HTTPException(status_code=404, detail="Setting not found")

        # Update the setting
        db_setting.company_name = setting.company_name
        db_setting.email = setting.email
        db_setting.phone = setting.phone
        db_setting.interview_required = setting.interview_required
        db_setting.session_id = setting.session_id
        db_setting.maximum_request_number=setting.maximum_request_number
        db_setting.student_response_deadline=setting.student_response_deadline
        db_setting.institution_validation_deadline=setting.institution_validation_deadline
        
        db.commit()
        db.refresh(db_setting)
        return db_setting
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    

    # Function to upload a logo for a db_setting
def upload_logo(db: Session, file: UploadFile = File(...)):
   
    try:
        # Check if the setting exists
        db_setting = db.query(SettingModel).first()
        if not db_setting:
            raise HTTPException(status_code=404, detail="Setting not found")

        # Step 1: Create the upload directory if it doesn't exist
        if not os.path.exists(settings.UPLOAD_DIRECTORY):
            os.makedirs(settings.UPLOAD_DIRECTORY)

        # Step 2: Save the uploaded file to disk
        if file:
            # Generate a unique filename using UUID
            file_extension = file.filename.split(".")[-1]  # Get file extension
            unique_filename = f"{uuid.uuid4()}.{file_extension}"  # Create unique filename
    
            file_location = f"{settings.UPLOAD_DIRECTORY}/{unique_filename}"  # Full path with unique name
    
            # Save the file to disk
            with open(file_location, "wb+") as file_object:
                shutil.copyfileobj(file.file, file_object)
        
            # Update the setting record with the new logo location
            db_setting.logo = unique_filename

        db.commit()
        db.refresh(db_setting)
        return db_setting
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
    
def get_logo(db: Session, file_name: str):
    file_path = os.path.join(settings.UPLOAD_DIRECTORY, file_name)
    
    # Check if file exists
    if not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="Logo not found")

    # Return the logo as a file response
    return FileResponse(file_path, media_type="image/jpeg", filename=file_name)
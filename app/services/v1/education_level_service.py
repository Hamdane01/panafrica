from sqlalchemy.orm import Session
from app.models.v1.education_level import EducationLevel as EducationLevelModel
from app.models.v1.training_level import TrainingLevel as TrainingLevelModel
from app.models.v1.student_education_level import StudentEducationLevel as StudentEducationLevelModel
from app.schemas.v1 import education_level as education_level_schemas
from typing import List, Optional
from fastapi import HTTPException
from app.utils.helpers import education_level_order_exists

def create_education_level(db: Session, education_level: education_level_schemas.EducationLevelInput):
    try:
        # Check if the education level order already exists in the database
        if education_level_order_exists(db, education_level.order):
            raise HTTPException(status_code=400, detail="Education level order already exists.")
    
        # Create a new EducationLevelModel instance with the provided details
        db_education_level = EducationLevelModel(
            name=education_level.name,  # Set the name of the education level
            order=education_level.order,  # Set the order of the education level
            level=education_level.level  # Set the level of the education level
        )
        
        # Add the new education level to the database session
        db.add(db_education_level)
        db.commit()  # Commit the transaction to save changes
        db.refresh(db_education_level)  # Refresh the instance with new data from the database
        
        return db_education_level  # Return the created education level
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the transaction on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise an HTTP exception with the error message


def get_education_levels(db: Session, skip: int, limit: int):
    try:
        # Retrieve a paginated list of education levels, ordered by their order attribute

        query = db.query(EducationLevelModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        education_levels = query.all()
        return education_levels  # Return the list of education levels
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the transaction on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise an HTTP exception with the error message


def get_education_level(db: Session, education_level_id: int):
    try:
        # Query the database for the education level
        db_education_level = db.query(EducationLevelModel).filter(EducationLevelModel.id == education_level_id).first()

        # Check if the education level was found
        if db_education_level is None:
            raise HTTPException(status_code=404, detail="Education Level not found")

        return db_education_level  # Return the found education level
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception

def update_education_level(db: Session, education_level_id: int,education_level: education_level_schemas.EducationLevelInput):
    try:
        # Query the database for the education level
        db_education_level = db.query(EducationLevelModel).filter(EducationLevelModel.id == education_level_id).first()

        # Check if the education level exists
        if db_education_level is None:
            raise HTTPException(status_code=404, detail="Education Level not found")
        
        # Check if the education level order already exists
        if education_level_order_exists(db, education_level.order, exclude_id=education_level_id):
            raise HTTPException(status_code=400, detail="Education level order already exists.")

        # Update the fields of the found education level
        db_education_level.name = education_level.name
        db_education_level.order = education_level.order
        db_education_level.level = education_level.level
        
        db.commit()  # Commit the changes to the database
        db.refresh(db_education_level)  # Refresh the instance to get updated data
        return db_education_level  # Return the updated education level

    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception

def delete_education_level(db: Session, education_level_id: int):
    try:
        # Check if the education level exists
        education_level = db.query(EducationLevelModel).filter_by(id=education_level_id).first()
        if not education_level:
            raise HTTPException(status_code=404, detail="Education Level not found")

        # Check if the education level is referenced in other tables
        is_referenced = (
            db.query(TrainingLevelModel).filter(TrainingLevelModel.min_education_level_id == education_level_id).first() or
            db.query(StudentEducationLevelModel).filter(StudentEducationLevelModel.education_level_id == education_level_id).first()
        )

        # Raise an exception if it is referenced
        if is_referenced:
            raise HTTPException(status_code=400, detail="Education Level is referenced in other records and cannot be deleted")

        # Delete the education level from the database
        db.delete(education_level)
        db.commit()  # Commit the changes
        return True  # Return success
    
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception


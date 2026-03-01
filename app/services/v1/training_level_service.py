from sqlalchemy.orm import Session
from app.models.v1.training_level import TrainingLevel as TrainingLevelModel
from app.models.v1.education_level import EducationLevel as EducationLevelModel
from app.models.v1.school_site_training_level import school_site_training_level as SchoolSiteTrainingLevelModel
from app.models.v1.filiere import Filiere as FiliereModel
from app.schemas.v1 import training_level as training_level_schemas
from typing import List, Optional
from fastapi import HTTPException
from app.utils.helpers import training_level_order_exists

def create_training_level(db: Session, training_level: training_level_schemas.TrainingLevelInput):
    """
    Creates a new training level after validating the order and minimum education level.

    Args:
        db (Session): The database session for querying.
        training_level (training_level_schemas.TrainingLevelInput): The training level data to be created.

    Returns:
        TrainingLevelModel: The created training level record.

    Raises:
        HTTPException:
            - 400: If the training level order already exists.
            - 404: If the specified minimum education level does not exist.
    """
    try:
        if training_level_order_exists(db, training_level.order):
            raise HTTPException(status_code=400, detail="Training level order already exists.")

        if not db.query(EducationLevelModel).filter(EducationLevelModel.id == training_level.min_education_level_id).first():
            raise HTTPException(status_code=404, detail="Education Level not found")

        db_training_level = TrainingLevelModel(
            name=training_level.name,
            order=training_level.order,
            min_education_level_id=training_level.min_education_level_id
        )
        db.add(db_training_level)
        db.commit()
        db.refresh(db_training_level)
        return db_training_level
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_training_levels(db: Session, skip: int, limit: int):
    """
    Retrieves a paginated list of training levels ordered by their order.

    Args:
        db (Session): The database session for querying.
        skip (int, optional): The number of records to skip for pagination. Defaults to 0.
        limit (int, optional): The maximum number of records to return. Defaults to 10.

    Returns:
        List[TrainingLevelModel]: A list of training levels.

    Raises:
        HTTPException: If an error occurs during the query.
    """
    try:

        query = db.query(TrainingLevelModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        training_levels = query.order_by(TrainingLevelModel.order).all()
        return training_levels
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_training_level(db: Session, training_level_id: int):
    """
    Retrieves a specific training level by its ID.

    Args:
        db (Session): The database session for querying.
        training_level_id (int): The ID of the training level to retrieve.

    Returns:
        TrainingLevelModel: The requested training level.

    Raises:
        HTTPException:
            - 404: If the training level is not found.
    """
    try:
        db_training_level = db.query(TrainingLevelModel).filter(TrainingLevelModel.id == training_level_id).first()
        if db_training_level is None:
            raise HTTPException(status_code=404, detail="Training level not found")
        return db_training_level
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def update_training_level(db: Session, training_level_id: int, training_level: training_level_schemas.TrainingLevelInput):
    """
    Updates an existing training level's information after validating the order and minimum education level.

    Args:
        db (Session): The database session for querying.
        training_level_id (int): The ID of the training level to update.
        training_level (training_level_schemas.TrainingLevelInput): The new training level data.

    Returns:
        TrainingLevelModel: The updated training level record.

    Raises:
        HTTPException:
            - 404: If the training level is not found or if the minimum education level does not exist.
            - 400: If the training level order already exists.
    """
    try:
        if not db.query(TrainingLevelModel).filter(TrainingLevelModel.id == training_level_id).first():
            raise HTTPException(status_code=404, detail="Training level not found")

        if training_level_order_exists(db, training_level.order, exclude_id=training_level_id):
            raise HTTPException(status_code=400, detail="Education level order already exists.")
    
        if not db.query(EducationLevelModel).filter(EducationLevelModel.id == training_level.min_education_level_id).first():
            raise HTTPException(status_code=404, detail="Education Level not found")
        
        db_training_level = db.query(TrainingLevelModel).filter(TrainingLevelModel.id == training_level_id).first()
        db_training_level.name = training_level.name
        db_training_level.order = training_level.order
        db_training_level.min_education_level_id = training_level.min_education_level_id
        db.commit()
        db.refresh(db_training_level)
        return db_training_level
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def delete_training_level(db: Session, training_level_id: int):
    """
    Deletes a training level after checking if it is referenced in other records.

    Args:
        db (Session): The database session for querying.
        training_level_id (int): The ID of the training level to delete.

    Returns:
        bool: True if the training level was successfully deleted.

    Raises:
        HTTPException:
            - 404: If the training level is not found.
            - 400: If the training level is referenced in other records and cannot be deleted.
    """
    try:
        if not db.query(TrainingLevelModel).filter_by(id=training_level_id).first():
            raise HTTPException(status_code=404, detail="Training level not found")

        # Check if the training level is referenced in any other table
        is_referenced = (
            db.query(FiliereModel).filter(FiliereModel.training_level_id == training_level_id).first() or
            db.query(SchoolSiteTrainingLevelModel).filter(SchoolSiteTrainingLevelModel.c.training_level_id == training_level_id).first()
        )

        if is_referenced:
            raise HTTPException(status_code=400, detail="Training level is referenced in other records and cannot be deleted")

        training_level = db.query(TrainingLevelModel).filter_by(id=training_level_id).first()
        db.delete(training_level)
        db.commit()
        return True
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


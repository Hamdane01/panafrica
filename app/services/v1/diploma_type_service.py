from sqlalchemy.orm import Session
from app.models.v1.diploma_type import DiplomaType as DiplomaTypeModel
from app.schemas.v1 import diploma_type as diploma_type_schemas
from typing import List, Optional
from fastapi import HTTPException

def create_diploma_type(db: Session, diploma_type: diploma_type_schemas.DiplomaTypeInput):
    try:
        
        # Create a new DiplomaTypeModel instance with the provided name
        db_diploma_type = DiplomaTypeModel(name=diploma_type.name)
        
        # Add the new diploma type to the session
        db.add(db_diploma_type)
        
        # Commit the changes to the database
        db.commit()
        
        # Refresh the instance to get the updated state from the database
        db.refresh(db_diploma_type)
        
        # Return the newly created diploma type
        return db_diploma_type
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_diploma_types(db: Session, search: str, skip: int, limit: int):
    try:
        # Retrieve diploma types with pagination
        query = db.query(DiplomaTypeModel)
        
        if search is not None:
            query = query.filter(
                (DiplomaTypeModel.name.ilike(f"%{search}%"))
            )
        
        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        diploma_types = query.all()
        return diploma_types  # Return the list of diploma types
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise an error


def get_diploma_type(db: Session, diploma_type_id: int):
    try:
        # Retrieve the diploma type by its ID
        db_diploma_type = db.query(DiplomaTypeModel).filter(DiplomaTypeModel.id == diploma_type_id).first()
        
        # Raise an error if the diploma type is not found
        if db_diploma_type is None:
            raise HTTPException(status_code=404, detail="Diploma type not found")
        
        return db_diploma_type  # Return the found diploma type
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise an error


def update_diploma_type(db: Session, diploma_type_id: int, diploma_type: diploma_type_schemas.DiplomaTypeInput):
    try:
        # Check if the diploma type exists
        db_diploma_type = db.query(DiplomaTypeModel).filter(DiplomaTypeModel.id == diploma_type_id).first()
        if not db_diploma_type:
            raise HTTPException(status_code=404, detail="Diploma type not found")

        # Update the diploma type name
        db_diploma_type.name = diploma_type.name
        db.commit()  # Commit changes to the database
        db.refresh(db_diploma_type)  # Refresh the instance with updated data
        return db_diploma_type  # Return the updated diploma type
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise an error


def delete_diploma_type(db: Session, diploma_type_id: int):
    try:
        # Check if the diploma type exists in the database
        db_diploma_type = db.query(DiplomaTypeModel).filter_by(id=diploma_type_id).first()
        if not db_diploma_type:
            raise HTTPException(status_code=404, detail="Diploma type not found")

        # Check if the diploma type is referenced in any other table
        # Modify this section according to your actual foreign key relationships
        is_referenced = False
        # Example: is_referenced = db.query(SomeModel).filter(SomeModel.diploma_type_id == diploma_type_id).first()
        
        # If the diploma type is referenced, prevent deletion and raise an error
        if is_referenced:
            raise HTTPException(status_code=400, detail="Diploma type is referenced in other records and cannot be deleted")

        # Delete the diploma type from the database
        db.delete(db_diploma_type)
        db.commit()  # Commit the changes to the database
        
        return {"message": "Diploma type successfully deleted"}  # Return success message
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error to maintain database integrity
        raise HTTPException(status_code=400, detail=str(e))  # Raise an error with the exception message
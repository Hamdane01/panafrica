from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models.v1.diploma_type import DiplomaType as DiplomaTypeModel
from app.models.v1.motif import Motif as MotifModel
from app.schemas.v1 import diploma_type as diploma_type_schemas
from app.schemas.v1 import motif as motif_schemas
from typing import List, Optional
from fastapi import HTTPException

def create_motif(db: Session, motif: motif_schemas.MotifInput):
    """
    Create a new motif in the database.
    
    Args:
        db: The database session
        motif: The motif input data
        
    Returns:
        The created motif
        
    Raises:
        HTTPException: If the motif name already exists or other database errors
    """
    try:
        # Check if motif with same name already exists
        existing_motif = db.query(MotifModel).filter(MotifModel.name == motif.name).first()
        if existing_motif:
            raise HTTPException(status_code=400, detail=f"Motif with name '{motif.name}' already exists")
            
        # Create a new MotifModel instance with the provided name
        db_motif = MotifModel(name=motif.name)
        
        # Add the new motif to the session
        db.add(db_motif)
        
        # Commit the changes to the database
        db.commit()
        
        # Refresh the instance to get the updated state from the database
        db.refresh(db_motif)
        
        # Return the newly created motif
        return db_motif
    
    except HTTPException as e:
        # Rollback transaction and re-raise HTTP exceptions
        db.rollback()
        raise e
        
    except IntegrityError as e:
        # Handle integrity errors (like unique constraints)
        db.rollback()
        # Check if it's a unique constraint violation
        if "unique constraint" in str(e).lower() or "duplicate key" in str(e).lower():
            raise HTTPException(status_code=400, detail=f"Motif with name '{motif.name}' already exists")
        else:
            raise HTTPException(status_code=400, detail=f"Database integrity error: {str(e)}")
    except HTTPException as e:
        raise e       
    except Exception as e:
        # Rollback the transaction for any other errors
        db.rollback()
        raise HTTPException(status_code=500, detail=f"An error occurred while creating the motif: {str(e)}")


def get_motifs(db: Session, search: str, skip: int, limit: int):
    try:
        # Retrieve motifs with pagination
        query = db.query(MotifModel)
        
        if search is not None:
            query = query.filter(
                (MotifModel.name.ilike(f"%{search}%"))
            )
        
        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        motifs = query.all()
        return motifs  # Return the list of motifs
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise an error


def get_motif(db: Session, motif_id: int):
    try:
        # Retrieve the motif by its ID
        db_motif = db.query(MotifModel).filter(MotifModel.id == motif_id).first()
        
        # Raise an error if the motif is not found
        if db_motif is None:
            raise HTTPException(status_code=404, detail="Motif not found")
        
        return db_motif  # Return the found motif
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise an error


def update_motif(db: Session, motif_id: int, motif: motif_schemas.MotifInput):
    try:
        # Check if the motif exists
        db_motif = db.query(MotifModel).filter(MotifModel.id == motif_id).first()
        if not db_motif:
            raise HTTPException(status_code=404, detail="Motif not found")

        # Update the motif name
        db_motif.name = motif.name
        db.commit()  # Commit changes to the database
        db.refresh(db_motif)  # Refresh the instance with updated data
        return db_motif  # Return the updated motif
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise an error

def delete_motif(db: Session, motif_id: int):
    try:
        # Check if the motif exists in the database
        db_motif = db.query(MotifModel).filter_by(id=motif_id).first()
        if not db_motif:
            raise HTTPException(status_code=404, detail="Motif not found")

        # Check if the motif is referenced in any other table
        # Modify this section according to your actual foreign key relationships
        is_referenced = False
        # Example: is_referenced = db.query(SomeModel).filter(SomeModel.motif_id == motif_id).first()
        
        # If the motif is referenced, prevent deletion and raise an error
        if is_referenced:
            raise HTTPException(status_code=400, detail="Motif is referenced in other records and cannot be deleted")

        # Delete the motif from the database
        db.delete(db_motif)
        db.commit()  # Commit the changes to the database
        
        return {"message": "Motif successfully deleted"}  # Return success message
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error to maintain database integrity
        raise HTTPException(status_code=400, detail=str(e))  # Raise an error with the exception message
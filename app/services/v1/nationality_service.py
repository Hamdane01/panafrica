from sqlalchemy.orm import Session
from app.models.v1.nationality import Nationality as NationalityModel
from app.models.v1.country import Country as CountryModel
from app.models.v1.student import Student as StudentModel
from app.schemas.v1 import nationality as nationality_schemas
from typing import List, Optional
from fastapi import HTTPException

def create_nationality(db: Session, nationality: nationality_schemas.NationalityInput):
  
    try:
        # Check if the associated country exists
        if not db.query(CountryModel).filter(CountryModel.id == nationality.country_id).first():
            raise HTTPException(status_code=404, detail="Country not found")

        # Create and add the new nationality
        db_nationality = NationalityModel(name=nationality.name, country_id=nationality.country_id)
        db.add(db_nationality)
        db.commit()
        db.refresh(db_nationality)
        return db_nationality
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the transaction on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception


def get_nationalities(db: Session, skip: int, limit: int):
    
    try:
        # Retrieve a list of nationalities from the database.

        query = db.query(NationalityModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        nationalities =query.all()
        return nationalities
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the transaction on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception


def get_nationality(db: Session, nationality_id: int):
    
    try:
        #Retrieve a nationality by its ID.
        db_nationality = db.query(NationalityModel).filter(NationalityModel.id == nationality_id).first()
        if db_nationality is None:
            raise HTTPException(status_code=404, detail="Nationality not found")
        return db_nationality

    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the transaction on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception


def update_nationality(db: Session, nationality_id: int,nationality: nationality_schemas.NationalityInput):
    try:
        # Check if the nationality exists
        db_nationality = db.query(NationalityModel).filter(NationalityModel.id == nationality_id).first()
        if db_nationality is None:
            raise HTTPException(status_code=404, detail="Nationality not found")

        # Check if the associated country exists
        if not db.query(CountryModel).filter(CountryModel.id == nationality.country_id).first():
            raise HTTPException(status_code=404, detail="Country not found")

        # Update nationality fields
        db_nationality.name = nationality.name
        db_nationality.country_id = nationality.country_id
        
        db.commit()
        db.refresh(db_nationality)
        return db_nationality

    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the transaction on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception

def delete_nationality(db: Session, nationality_id: int):
    try:
        # Check if the nationality exists
        nationality = db.query(NationalityModel).filter_by(id=nationality_id).first()
        if not nationality:
            raise HTTPException(status_code=404, detail="Nationality not found")

        # Check if the nationality is referenced in any other table
        is_referenced = db.query(StudentModel).filter(StudentModel.nationality_id == nationality_id).first()
        if is_referenced:
            raise HTTPException(status_code=400, detail="Nationality is referenced in other records and cannot be deleted")

        # Delete the nationality
        db.delete(nationality)
        db.commit()
        return True
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the transaction on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception


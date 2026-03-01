from sqlalchemy.orm import Session
from app.models.v1.country import Country as CountryModel
from app.models.v1.city import City as CityModel
from app.models.v1.nationality import Nationality as NationalityModel
from app.models.v1.school import School as SchoolModel
from app.models.v1.student_education_level import StudentEducationLevel as StudentEducationLevelModel
from app.models.v1.user import User as UserModel
from app.schemas.v1 import country as country_schemas
from typing import List, Optional
from fastapi import HTTPException

from app.utils.cache_utils import cache_objects_with_params

def create_country(db: Session, country: country_schemas.CountryInput):
    """
    Create a new country in the database.
    """
    try:
        # Create a new country instance with the provided name
        db_country = CountryModel(name=country.name)
        
        # Add the new country to the session
        db.add(db_country)
        
        # Commit the transaction to save the new country
        db.commit()
        
        # Refresh the instance to reflect the saved data
        db.refresh(db_country)
        
        # Return the newly created country
        return db_country
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error
        db.rollback()
        
        # Raise an HTTP exception with the error message
        raise HTTPException(status_code=400, detail=str(e))

@cache_objects_with_params(
    namespace="country",
    prefix="get_countries",
    expire=60*60*24*30*6, # 6 months
    ignore_params=["db"]
)
def get_countries(db: Session, skip: int, limit: int):
    print("Cache miss")
    """
    Retrieve a list of countries with pagination.
    """
    try:
        # Query the database for countries, applying skip and limit for pagination

        query = db.query(CountryModel)
        
        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        countries = query.all()
        
        # Return the list of countries
        return countries
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error
        db.rollback()
        
        # Raise an HTTP exception with the error message
        raise HTTPException(status_code=400, detail=str(e))

@cache_objects_with_params(
    namespace="country",
    prefix="get_country",
    expire=60*60*24*30*6, # 6 months
    ignore_params=["db"]
)
def get_country(db: Session, country_id: int):
    """
    Retrieve a specific country by its ID.
    """
    try:
        # Query the database for the country with the given ID
        db_country = db.query(CountryModel).filter(CountryModel.id == country_id).first()
        
        # If the country is not found, raise a 404 error
        if db_country is None:
            raise HTTPException(status_code=404, detail="Country not found")
        
        # Return the found country
        return db_country
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error
        db.rollback()
        
        # Raise an HTTP exception with the error message
        raise HTTPException(status_code=400, detail=str(e))


def update_country(db: Session, country_id: int, country: country_schemas.CountryInput):
    try:
        # Check if the country exists in the database
        if not db.query(CountryModel).filter(CountryModel.id == country_id).first():
            raise HTTPException(status_code=404, detail="Country not found")

        # Fetch the existing country entry
        db_country = db.query(CountryModel).filter(CountryModel.id == country_id).first()

        # Update the country's name
        db_country.name = country.name
        
        # Commit the changes to the database
        db.commit()
        
        # Refresh the session to get the updated country data
        db.refresh(db_country)

        # Return the updated country object
        return db_country
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback transaction in case of an error
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def delete_country(db: Session, country_id: int):
    try:
        # Check if the country exists in the database
        if not db.query(CountryModel).filter_by(id=country_id).first():
            raise HTTPException(status_code=404, detail="Country not found")

        # Check if the country is referenced in other tables
        is_referenced = (
            db.query(CityModel).filter(CityModel.country_id == country_id).first() or 
            db.query(NationalityModel).filter(NationalityModel.country_id == country_id).first() or 
            db.query(SchoolModel).filter(SchoolModel.country_id == country_id).first() or
            db.query(StudentEducationLevelModel).filter(StudentEducationLevelModel.country_id == country_id).first()
        )

        # If referenced, prevent deletion and raise an error
        if is_referenced:
            raise HTTPException(status_code=400, detail="Country is referenced in other records and cannot be deleted")

        # Fetch the country entry for deletion
        country = db.query(CountryModel).filter_by(id=country_id).first()

        # Delete the country from the database
        db.delete(country)
        
        # Commit the transaction
        db.commit()

        # Return True indicating successful deletion
        return True
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback transaction in case of an error
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

from sqlalchemy.orm import Session
from app.models.v1.city import City as CityModel
from app.models.v1.country import Country as CountryModel
from app.models.v1.school import School as SchoolModel
from app.models.v1.student import Student as StudentModel
from app.models.v1.nationality import Nationality as NationalityModel
from app.models.v1.student_education_level import StudentEducationLevel as StudentEducationLevelModel

from app.schemas.v1 import city as city_schemas
from typing import List, Optional
from fastapi import HTTPException

from app.utils.cache_utils import cache_json_with_params, cache_objects_with_params

def create_city(db: Session, city: city_schemas.CityInput):
    # Creates a new city in the database.
    
    try:
        # Check if the specified country exists.
        if not db.query(CountryModel).filter(CountryModel.id == city.country_id).first():
            raise HTTPException(status_code=404, detail="Country not found")
        
        # Create and add the new city.
        db_city = CityModel(name=city.name, country_id=city.country_id)
        db.add(db_city)
        db.commit()
        db.refresh(db_city)  # Refresh the city data.
        return db_city
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error.
        raise HTTPException(status_code=400, detail=str(e))
    
@cache_objects_with_params(
    namespace="city",
    prefix="get_cities",
    expire=60*60*24*30*6, # 6 months
    ignore_params=["db"]
)
def get_cities(db: Session, skip: int, limit: int):
    # Retrieves a list of cities with pagination.
    try:
        query = db.query(CityModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        cities = query.all()  # Get cities.
        return cities
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error.
        raise HTTPException(status_code=400, detail=str(e))


@cache_objects_with_params(
    namespace="city",
    prefix="search_cities",
    expire=60*60*24*30, # 30 days
    ignore_params=["db"],
    extras=["search_city:search"]
)
def search_cities(db: Session, search_city: city_schemas.SearchCitiesInput, skip: int, limit: int):
    # Searches for cities based on the input criteria.
    
    try:
        nationality = db.query(NationalityModel).filter(NationalityModel.id == search_city.nationality_id).first()
        country_ids = search_city.country_ids
        
        if search_city.nationality_id and nationality:
            country_ids = [nationality.country_id]
        
        query = db.query(CityModel).filter(CityModel.name.ilike(f"%{search_city.search}%"))  # Search by name.
        
        if country_ids:
            query = query.filter(CityModel.country_id.in_(country_ids))  # Filter by country if provided.


        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)
        
        cities = query.all()  # Get cities with pagination.

        return cities
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error.
        raise HTTPException(status_code=400, detail=str(e))


@cache_objects_with_params(
    namespace="city",
    prefix="get_city",
    expire=60*60*24*30*6, # 6 months
    ignore_params=["db"]
)
def get_city(db: Session, city_id: int):
    # Retrieves a specific city by its ID.
    
    try:
        db_city = db.query(CityModel).filter(CityModel.id == city_id).first()  # Get city by ID.
        
        if db_city is None:
            raise HTTPException(status_code=404, detail="City not found")  # Not found error.
        
        return db_city
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error.
        raise HTTPException(status_code=400, detail=str(e))


def update_city(db: Session, city_id: int, city: city_schemas.CityInput):
    # Updates an existing city's details.
    
    try:
        if not db.query(CityModel).filter(CityModel.id == city_id).first():
            raise HTTPException(status_code=404, detail="City not found")  # Not found error.
        
        if not db.query(CountryModel).filter(CountryModel.id == city.country_id).first():
            raise HTTPException(status_code=404, detail="Country not found")  # Not found error.
        
        db_city = db.query(CityModel).filter(CityModel.id == city_id).first()  # Get city to update.
        db_city.name = city.name
        db_city.country_id = city.country_id
        db.commit()  # Commit changes.
        db.refresh(db_city)  # Refresh the city data.
        return db_city
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error.
        raise HTTPException(status_code=400, detail=str(e))


def delete_city(db: Session, city_id: int):
    # Deletes a city from the database.
    
    try:
        if not db.query(CityModel).filter_by(id=city_id).first():
            raise HTTPException(status_code=404, detail="City not found")  # Not found error.

        # Check for references to this city in other tables.
        is_referenced = (
            db.query(SchoolModel).filter(SchoolModel.city_id == city_id).first() or
            db.query(StudentEducationLevelModel).filter(StudentEducationLevelModel.city_id == city_id).first() or
            db.query(StudentModel).filter(StudentModel.city_id == city_id).first()
        )
        
        if is_referenced:
            raise HTTPException(status_code=400, detail="City is referenced in other records and cannot be deleted")  # Reference error.

        city = db.query(CityModel).filter_by(id=city_id).first()  # Get city to delete.
        db.delete(city)  # Delete city.
        db.commit()  # Commit changes.
        return True  # Success.
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error.
        raise HTTPException(status_code=400, detail=str(e))



from sqlalchemy.orm import Session
from app.models.v1.currency import Currency as CurrencyModel
from app.models.v1.city import City as CityModel
from app.models.v1.nationality import Nationality as NationalityModel
from app.models.v1.school import School as SchoolModel
from app.models.v1.student_education_level import StudentEducationLevel as StudentEducationLevelModel
from app.models.v1.user import User as UserModel
from app.schemas.v1 import currency as currency_schemas
from typing import List, Optional
from fastapi import HTTPException

def create_currency(db: Session, currency: currency_schemas.CurrencyInput):
    """
    Create a new currency in the database.
    """
    try:
        # Create a new currency instance with the provided name
        db_currency = CurrencyModel(name=currency.name,code=currency.code)
        
        # Add the new currency to the session
        db.add(db_currency)
        
        # Commit the transaction to save the new currency
        db.commit()
        
        # Refresh the instance to reflect the saved data
        db.refresh(db_currency)
        
        # Return the newly created currency
        return db_currency
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error
        db.rollback()
        
        # Raise an HTTP exception with the error message
        raise HTTPException(status_code=400, detail=str(e))

def get_currencies(db: Session, skip: int, limit: int):
    """
    Retrieve a list of currencies with pagination.
    """
    try:
        # Query the database for currencies, applying skip and limit for pagination

        query = db.query(CurrencyModel)
        
        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        currencies = query.all()
        
        # Return the list of currencies
        return currencies
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error
        db.rollback()
        
        # Raise an HTTP exception with the error message
        raise HTTPException(status_code=400, detail=str(e))

def get_currency(db: Session, currency_id: int):
    """
    Retrieve a specific currency by its ID.
    """
    try:
        # Query the database for the currency with the given ID
        db_currency = db.query(CurrencyModel).filter(CurrencyModel.id == currency_id).first()
        
        # If the currency is not found, raise a 404 error
        if db_currency is None:
            raise HTTPException(status_code=404, detail="Currency not found")
        
        # Return the found currency
        return db_currency
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error
        db.rollback()
        
        # Raise an HTTP exception with the error message
        raise HTTPException(status_code=400, detail=str(e))


def update_currency(db: Session, currency_id: int, currency: currency_schemas.CurrencyInput):
    try:
        # Check if the currency exists in the database
        if not db.query(CurrencyModel).filter(CurrencyModel.id == currency_id).first():
            raise HTTPException(status_code=404, detail="Currency not found")

        # Fetch the existing currency entry
        db_currency = db.query(CurrencyModel).filter(CurrencyModel.id == currency_id).first()

        # Update the currency's name
        db_currency.name = currency.name
        db_currency.code=currency.code
        
        # Commit the changes to the database
        db.commit()
        
        # Refresh the session to get the updated currency data
        db.refresh(db_currency)

        # Return the updated currency object
        return db_currency
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback transaction in case of an error
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def delete_currency(db: Session, currency_id: int):
    try:
        # Check if the currency exists in the database
        if not db.query(CurrencyModel).filter_by(id=currency_id).first():
            raise HTTPException(status_code=404, detail="Currency not found")

        # Check if the currency is referenced in other tables
        is_referenced = (
            db.query(CityModel).filter(CityModel.currency_id == currency_id).first() or 
            db.query(NationalityModel).filter(NationalityModel.currency_id == currency_id).first() or 
            db.query(SchoolModel).filter(SchoolModel.currency_id == currency_id).first() or
            db.query(StudentEducationLevelModel).filter(StudentEducationLevelModel.currency_id == currency_id).first()
        )

        # If referenced, prevent deletion and raise an error
        if is_referenced:
            raise HTTPException(status_code=400, detail="Currency is referenced in other records and cannot be deleted")

        # Fetch the currency entry for deletion
        currency = db.query(CurrencyModel).filter_by(id=currency_id).first()

        # Delete the currency from the database
        db.delete(currency)
        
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

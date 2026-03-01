from sqlalchemy.orm import Session
from app.models.v1.billing_info import BillingInfo as BillingInfoModel
from app.models.v1.user import User as UserModel
from app.schemas.v1 import billing_info as billing_info_schemas
from fastapi import HTTPException
from app.models.v1.country import Country as CountryModel
from app.models.v1.city import City as CityModel

def get_billing_info(db: Session, user_id: int):
    try:
       if not db.query(UserModel).filter(UserModel.id == user_id).first():
            raise HTTPException(status_code=404, detail="User not found")
       
       return db.query(BillingInfoModel).filter(BillingInfoModel.user_id == user_id).first()
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

def create_billing_info(db: Session, billing_info: billing_info_schemas.BillingInfoInput, user_id: int):
    try:

        # Check if the provided country exists
        country = db.query(CountryModel).filter(CountryModel.id == billing_info.country_id).first()
        
        # Check if the provided city exists and is part of the given country
        city = db.query(CityModel).filter(CityModel.id == billing_info.city_id, CityModel.country_id == billing_info.country_id).first()

        if not country:
            raise HTTPException(status_code=404, detail="No valid country found")

        if not city:
            raise HTTPException(status_code=404, detail="No valid city found for the given country")

        if not db.query(UserModel).filter(UserModel.id == user_id).first():
            raise HTTPException(status_code=404, detail="User not found")

        db_billing_info = BillingInfoModel(user_id=user_id, **billing_info.dict())
        db.add(db_billing_info)
        db.commit()
        db.refresh(db_billing_info)
        return db_billing_info

    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

def update_billing_info(db: Session, billing_info_id: int, update_data: billing_info_schemas.BillingInfoInput):

    try:

        # Check if the provided country exists
        country = db.query(CountryModel).filter(CountryModel.id == update_data.country_id).first()
        
        # Check if the provided city exists and is part of the given country
        city = db.query(CityModel).filter(CityModel.id == update_data.city_id, CityModel.country_id == update_data.country_id).first()

        if not country:
            raise HTTPException(status_code=404, detail="No valid country found")

        if not city:
            raise HTTPException(status_code=404, detail="No valid city found for the given country")
         
        db_billing_info = db.query(BillingInfoModel).filter(BillingInfoModel.id == billing_info_id).first()
        if not db_billing_info:
            return None
        for key, value in update_data.dict(exclude_unset=True).items():
            setattr(db_billing_info, key, value)
        db.commit()
        db.refresh(db_billing_info)
        return db_billing_info
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

def delete_billing_info(db: Session, billing_info_id: int):
    try:
        db_billing_info = db.query(BillingInfoModel).filter(BillingInfoModel.id == billing_info_id).first()
        if db_billing_info:
            db.delete(db_billing_info)
            db.commit()
        return db_billing_info
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

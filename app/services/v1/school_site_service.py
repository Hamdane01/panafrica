from sqlalchemy.orm import Session
from sqlalchemy import asc, desc, case, cast, Float
from app.models.v1.permissions_category import PermissionsCategoryEnum
from app.models.v1.school_site import SchoolSite as SchoolSiteModel
from app.models.v1.school import School as SchoolModel
from app.models.v1.filiere_school_site_session import FiliereSchoolSiteSession as FiliereSchoolSiteSessionModel
from app.models.v1.school_site_training_level import school_site_training_level as SchoolSiteTrainingLevelModel
from app.models.v1.filiere_school_site_access_condition import filiere_school_site_access_conditions as FiliereSchoolSiteAccessConditionModel
from app.models.v1.training_level import TrainingLevel as TrainingLevelModel
from app.schemas.v1 import school_site as school_site_schemas
from app.schemas.v1 import user as user_schemas
from app.schemas.v1 import school_site_training_level as school_site_training_level_schemas
from fastapi import HTTPException, File, UploadFile
from fastapi.responses import FileResponse
from app.models.v1.country import Country as CountryModel
from app.models.v1.city import City as CityModel
from app.models.v1.setting import Setting as SettingModel
from app.models.v1.user import User as UserModel
from app.models.v1.role import Role as RoleModel
from app.models.v1.filiere import Filiere as FiliereModel
from app.models.v1.domain import Domain as DomainModel
from app.models.v1.education_level import EducationLevel as EducationLevelModel
from app.models.v1.rating import Rating as RatingModel
from app.models.v1.student_session import StudentSession as StudentSessionModel
from app.utils.config import settings
import os;
import uuid;
import shutil
from app.utils.helpers import user_has_role
import logging


# Create a logger instance
logger = logging.getLogger(__name__)


def create_school_site(db: Session, school_site: school_site_schemas.SchoolSiteInput, current_user: user_schemas.User = None):
    
    try:
        # Check if the provided country exists
        country = db.query(CountryModel).filter(CountryModel.id == school_site.country_id).first()
        
        # Check if the provided city exists and is part of the given country
        city = db.query(CityModel).filter(CityModel.id == school_site.city_id, CityModel.country_id == school_site.country_id).first()
        

        # Check if the provided user exists and is assigned the 'school' role
        #user = db.query(UserModel).join(UserModel.roles).filter(RoleModel.short_name == "school", UserModel.id == school_site.user_id).first()

        if not country:
            raise HTTPException(status_code=404, detail="No valid country found")

        if not city:
            raise HTTPException(status_code=404, detail="No valid city found for the given country")

        """ if not user:
            raise HTTPException(status_code=404, detail="No valid user with 'school' role found") """
        
        # Validate session settings
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Create the new school site entry
        db_school_site = SchoolSiteModel(
            name=school_site.name,
            emails=school_site.emails,
            phones=school_site.phones,
            website=school_site.website,
            address=school_site.address,
            description=school_site.description,
            country_id=school_site.country_id,
            city_id=school_site.city_id,
            school_id = school_site.school_id,
            language= school_site.language,
            custom_language= school_site.custom_language,
            education_system= school_site.education_system,
            custom_education_system= school_site.custom_education_system,
            services_offered= school_site.services_offered,
            average_tuition_fee = school_site.average_tuition_fee,
            facilities = school_site.facilities
        )

        # Add the school site to the session and commit the transaction
        db.add(db_school_site)
        db.commit()
        db.refresh(db_school_site)

        # Handle school_sites for the Filiere
        if school_site.filiere_ids:
            for filiere_id in school_site.filiere_ids:
                db_filiere = db.query(FiliereModel).filter(FiliereModel.id == filiere_id).first()
                if db_filiere:
                    # Create a new FiliereSchoolSiteSession entry
                    db_filiere_school_site_session = FiliereSchoolSiteSessionModel(
                        filiere_id=filiere_id,
                        school_site_id=db_school_site.id,
                        session_id=setting.session_id
                    )
                    db.add(db_filiere_school_site_session)
                    db.commit()  # Commit the new FiliereSchoolSiteSession to the database
                    db.refresh(db_filiere_school_site_session)  # Refresh to get the updated data

        return db_school_site
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def get_school_sites(db: Session,search:str,  school_id:int, skip: int, limit: int, current_user: user_schemas.User = None):
    
    try:
        # Retrieve school_sites from the database, applying pagination

        
        query = db.query(SchoolSiteModel).join(CountryModel).join(CityModel).filter(
            (SchoolSiteModel.name.ilike(f"%{search}%")) |            
            (SchoolSiteModel.emails.any(f"%{search}%")) | 
            (SchoolSiteModel.phones.any(f"%{search}%")) |
            (SchoolSiteModel.website.ilike(f"%{search}%")) | 
            (SchoolSiteModel.description.ilike(f"%{search}%")) | 
            (CountryModel.name.ilike(f"%{search}%")) | 
            (CityModel.name.ilike(f"%{search}%")))

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)
            
        if school_id is not None:
            query = query.filter(SchoolSiteModel.school_id == school_id)

            
        # if user_id is not None:
        #     query=query.filter(SchoolSiteModel.user_id==user_id)

        if current_user:
            if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
                query=query.filter(SchoolSiteModel.school_id==current_user.school_id)

        school_sites = query.all()

        return school_sites
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))



def get_school_site(db: Session, school_site_id: int):
    
    try:
        # Retrieve the school site by ID
        db_school_site = db.query(SchoolSiteModel).filter(SchoolSiteModel.id == school_site_id).first()
        
        if db_school_site is None:
            raise HTTPException(status_code=404, detail="School Site not found")
        
        return db_school_site
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback any changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def get_disable_school_sites(db: Session, skip: int, limit: int, current_user: user_schemas.User = None):
   
    try:
        # Retrieve inactive school_sites with pagination

        query = db.query(SchoolSiteModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        if user_has_role(current_user,  PermissionsCategoryEnum.SCHOOL_ADMIN):
            query=query.filter(SchoolSiteModel.school_id==current_user.school_id)

        return query.filter(SchoolSiteModel.is_active == False).all()
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback any changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def get_active_school_sites(db: Session, skip: int, limit: int, current_user: user_schemas.User = None):
   
    try:
        # Retrieve active school_sites with pagination

        query = db.query(SchoolSiteModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
            query=query.filter(SchoolSiteModel.school_id==current_user.school_id)

        return query.filter(SchoolSiteModel.is_active == True).all()
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback any changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def get_school_sites_has_filieres(db: Session, skip: int, limit: int, current_user: user_schemas.User = None):
   
    try:
        # Retrieve the current session setting
        setting = db.query(SettingModel).first()

        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")
        
        query = db.query(SchoolSiteModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
            query=query.filter(SchoolSiteModel.school_id==current_user.school_id)

        # Retrieve school_sites that have filieres in the current session and are active
        return query.join(FiliereSchoolSiteSessionModel).filter(
            FiliereSchoolSiteSessionModel.session_id == setting.session_id,
            SchoolSiteModel.is_active == True
        ).all()
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback any changes if there's an error
        raise HTTPException(status_code=400, detail=str(e))


def search_school_sites(db: Session, search_school_site: school_site_schemas.SearchSchoolSitesInput, skip: int, limit: int, current_user: user_schemas.User = None):
    """
    Search school_sites based on various criteria such as name, email, phone, website, description,
    and filters for school site type, location, user, filiere details, and more.

    """
    try:
        # Retrieve the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")
        
        # Basic search query for school site based on general fields (name, email, phone, website, description)
        query = db.query(SchoolSiteModel).filter(
            (SchoolSiteModel.name.ilike(f"%{search_school_site.search}%")) |            
            (SchoolSiteModel.emails.any(f"%{search_school_site.search}%")) | 
            (SchoolSiteModel.phones.any(f"%{search_school_site.search}%")) |
            (SchoolSiteModel.website.ilike(f"%{search_school_site.search}%")) | 
            (SchoolSiteModel.description.ilike(f"%{search_school_site.search}%"))
        ).join(FiliereSchoolSiteSessionModel)\
          .join(FiliereModel)\
          .join(SchoolModel)\
          .join(FiliereModel.training_level)\
          .join(FiliereModel.domain)\
          .join(CountryModel, CountryModel.id == SchoolSiteModel.country_id)\
          .join(CityModel, CityModel.id == SchoolSiteModel.city_id)\
          #.join(UserModel, UserModel.id == SchoolSiteModel.user_id)

        # Apply filters based on the input criteria
        if search_school_site.type:
            query = query.filter(SchoolModel.type == search_school_site.type)

        if search_school_site.country_ids:
            query = query.filter(SchoolSiteModel.country_id.in_(search_school_site.country_ids))

        if search_school_site.city_ids:
            query = query.filter(SchoolSiteModel.city_id.in_(search_school_site.city_ids))

        if search_school_site.school_id:
            query = query.filter(SchoolSiteModel.school_id == search_school_site.school_id)

        if search_school_site.filiere_ids:
            query = query.filter(FiliereSchoolSiteSessionModel.filiere_id.in_(search_school_site.filiere_ids))

        if search_school_site.training_type:
            query = query.filter(FiliereModel.training_type == search_school_site.training_type)

        if search_school_site.formation_duration:
            query = query.filter(FiliereModel.formation_duration == search_school_site.formation_duration)

        if search_school_site.domain_ids:
            query = query.filter(FiliereModel.domain_id.in_(search_school_site.domain_ids))

        if search_school_site.training_level_id:
            query = query.filter(FiliereModel.training_level_id == search_school_site.training_level_id)

        if search_school_site.min_education_level_ids:
            query = query.join(TrainingLevelModel.min_education_level)
            query = query.filter(TrainingLevelModel.min_education_level_id.in_(search_school_site.min_education_level_ids))

        if search_school_site.price:
            raw_min, raw_max = search_school_site.price

            try:
                min_val = float(raw_min) if raw_min is not None else 0.0
                max_val = float(raw_max) if raw_max is not None else float('inf')

                if min_val > max_val:
                    min_val, max_val = max_val, min_val  # Swap if user reversed the values

                query = query.filter(
                    case(
                        (SchoolSiteModel.average_tuition_fee.is_(None), 0),
                        (True, cast(SchoolSiteModel.average_tuition_fee, Float))
                    ).between(min_val, max_val)
                )
            except (TypeError, ValueError):
                # Optionally log or ignore if values are invalid (e.g. non-numeric string)
                pass


        # Ensure that the school site is active and has a filiere in the current session
        query = query.filter(FiliereSchoolSiteSessionModel.session_id == setting.session_id)\
                     .filter(SchoolSiteModel.is_active == True)

        # Sort by the specified column, if provided
        if search_school_site.sort_by in ['creation_date', 'type']:
            column = getattr(SchoolSiteModel, "created_at", None)

        if search_school_site.sort_by in ['name']:
            column = getattr(SchoolSiteModel, search_school_site.sort_by.value, None)
            
        if search_school_site.sort_by in ['type']:
            column = getattr(SchoolModel, search_school_site.sort_by.value, None)
            

        elif search_school_site.sort_by == "country":
            column = getattr(CountryModel, "name", None)

        elif search_school_site.sort_by == "city":
            column = getattr(CityModel, "name", None)

        elif search_school_site.sort_by == "user":
            column = getattr(UserModel, "first_name", None)

        elif search_school_site.sort_by == "filiere":
            column = getattr(FiliereModel, "name", None)

        elif search_school_site.sort_by in ['training_type', 'formation_duration']:
            column = getattr(FiliereModel, search_school_site.sort_by.value, None)

        elif search_school_site.sort_by == "domain":
            column = getattr(DomainModel, "name", None)

        elif search_school_site.sort_by == "training_level":
            column = getattr(TrainingLevelModel, "order", None)

        elif search_school_site.sort_by == "min_education_level":
            column = getattr(EducationLevelModel, "order", None)

        elif search_school_site.sort_by == "price":
            column = getattr(SchoolSiteModel, "average_tuition_fee", None)

        elif search_school_site.sort_by == "rating":
            column = getattr(SchoolSiteModel, "average_rating", None)

        # Order the results based on the specified sorting direction
        if search_school_site.order == 'asc':
            query = query.order_by(asc(column))

        elif search_school_site.order == 'desc':
            query = query.order_by(desc(column))

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        if current_user:   
            if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
                query=query.filter(SchoolSiteModel.school_id==current_user.school_id)

        # Apply pagination and return the result
        school_sites = query.all()
        return school_sites
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback in case of any error
        logger.error("An error occurred: %s", str(e), exc_info=True)
        raise HTTPException(status_code=400, detail=str(e))


def update_school_site(db: Session, school_site_id: int, school_site: school_site_schemas.SchoolSiteInput, current_user: user_schemas.User = None):

    #Update the details of an existing school based on the provided input data.

    try:
        # Check if the school site exists
        if not db.query(SchoolSiteModel).filter(SchoolSiteModel.id == school_site_id).first():
            raise HTTPException(status_code=404, detail="SchoolSite not found")

        # Validate the provided country
        country = db.query(CountryModel).filter(CountryModel.id == school_site.country_id).first()
        if not country:
            raise HTTPException(status_code=404, detail="No valid country found")

        # Validate the provided city (ensure it's in the correct country)
        city = db.query(CityModel).filter(CityModel.id == school_site.city_id)\
                                  .filter(CityModel.country_id == school_site.country_id).first()
        if not city:
            raise HTTPException(status_code=404, detail="No valid City found")

        # Validate the provided user (ensure they have the "school" role)

        # user = db.query(UserModel).join(UserModel.roles)\
        #                           .filter(RoleModel.short_name == "school")\
        #                           .filter(UserModel.id == current_user.id).first()
        # if not user:
        #     raise HTTPException(status_code=404, detail="No valid User found")

        # Validate session settings
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Retrieve the school site record to update
        db_school_site = db.query(SchoolSiteModel).filter(SchoolSiteModel.id == school_site_id).first()

        # Update school site attributes
        db_school_site.name = school_site.name
        db_school_site.emails = school_site.emails
        db_school_site.phones = school_site.phones
        #db_school_site.type = school_site.type
        db_school_site.website = school_site.website
        db_school_site.address = school_site.address
        db_school_site.description = school_site.description
        db_school_site.country_id = school_site.country_id
        db_school_site.city_id = school_site.city_id
        #db_school_site.user_id = school_site.user_id
        db_school_site.school_id = school_site.school_id
        db_school_site.language= school_site.language
        db_school_site.custom_language= school_site.custom_language
        db_school_site.education_system= school_site.education_system
        db_school_site.custom_education_system= school_site.custom_education_system
        db_school_site.services_offered= school_site.services_offered
        db_school_site.average_tuition_fee = school_site.average_tuition_fee
        db_school_site.facilities = school_site.facilities

        # Commit the changes to the database
        db.commit()
        db.refresh(db_school_site)  # Refresh the school site instance to reflect the updated data

          # Handle school_sites for the Filiere
        if school_site.filiere_ids:
            for filiere_id in school_site.filiere_ids:
                db_filiere = db.query(FiliereModel).filter(FiliereModel.id == filiere_id).first()
                if db_filiere:
                    # Check if a session already exists for the Filiere and school
                    db_filiere_school_site_session = db.query(FiliereSchoolSiteSessionModel).filter_by(
                        filiere_id=db_filiere.id,
                        session_id=setting.session_id,
                        school_site_id=school_site_id
                    ).first()

                    if db_filiere_school_site_session:
                        # Update the existing session
                        db_filiere_school_site_session.filiere_id = filiere_id
                    else:
                        # Add a new session
                        db_filiere_school_site_session = FiliereSchoolSiteSessionModel(
                            filiere_id=db_filiere.id,
                            session_id=setting.session_id,
                            school_site_id=school_site_id
                        )
                        db.add(db_filiere_school_site_session)

                   
                    db.commit()  # Commit the new FiliereSchoolSiteSession to the database
                    db.refresh(db_filiere_school_site_session)  # Refresh to get the updated data


            # Remove any school site sessions not included in the updated list
            filiere_school_site_sessions_to_delete = db.query(FiliereSchoolSiteSessionModel).filter(
                FiliereSchoolSiteSessionModel.school_site_id == db_school_site.id,
                FiliereSchoolSiteSessionModel.session_id == setting.session_id,
                ~FiliereSchoolSiteSessionModel.filiere_id.in_(school_site.filiere_ids)
            ).all()

            for filiere_school_site_session_to_delete in filiere_school_site_sessions_to_delete:
                # Check if the session is referenced in any other table
                is_referenced = db.query(FiliereSchoolSiteAccessConditionModel).filter(
                    FiliereSchoolSiteAccessConditionModel.c.filiere_school_site_session_id == filiere_school_site_session_to_delete.id
                ).first()

                if not is_referenced:
                    db.delete(filiere_school_site_session_to_delete)

        
        return db_school_site  # Return the updated school
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback in case of any error
        raise HTTPException(status_code=400, detail=str(e))


def delete_school_site(db: Session, school_site_id: int):

    #Deletes a school site from the database if it is not referenced in other records.

    try:
        # Check if the school site exists
        if not db.query(SchoolSiteModel).filter_by(id=school_site_id).first():
            raise HTTPException(status_code=404, detail="SchoolSite not found")

        # Check if the school site is referenced in other tables (FiliereSchoolSiteSessionModel or SchoolSiteTrainingLevelModel)
        is_referenced = (
            db.query(FiliereSchoolSiteSessionModel).filter(FiliereSchoolSiteSessionModel.school_site_id == school_site_id).first() or
            db.query(SchoolSiteTrainingLevelModel).filter(SchoolSiteTrainingLevelModel.c.school_site_id == school_site_id).first() or
            db.query(StudentSessionModel).filter(StudentSessionModel.school_site_id == school_site_id).first() or
            db.query(RatingModel).filter(RatingModel.school_site_id == school_site_id).first()

        )

        if is_referenced:
            raise HTTPException(status_code=400, detail="SchoolSite is referenced in other records and cannot be deleted")

        # If not referenced, delete the school site
        school_site = db.query(SchoolSiteModel).filter_by(id=school_site_id).first()
        db.delete(school_site)
        db.commit()
        return True
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def activate_school_site(db: Session, school_site_id: int):

    #Activates a school site by setting its `is_active` status to True.

    try:
        # Check if the school site exists
        if not db.query(SchoolSiteModel).filter(SchoolSiteModel.id == school_site_id).first():
            raise HTTPException(status_code=404, detail="School Site not found")

        # Activate the school site
        db_school_site = db.query(SchoolSiteModel).filter(SchoolSiteModel.id == school_site_id).first()
        db_school_site.is_active = True
        db.commit()
        db.refresh(db_school_site)
        return db_school_site
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def disactivate_school_site(db: Session, school_site_id: int):

    #Deactivates a school site by setting its `is_active` status to False.

    try:
        # Check if the school site exists
        if not db.query(SchoolSiteModel).filter(SchoolSiteModel.id == school_site_id).first():
            raise HTTPException(status_code=404, detail="SchoolSite not found")

        # Deactivate the school site
        db_school_site = db.query(SchoolSiteModel).filter(SchoolSiteModel.id == school_site_id).first()
        db_school_site.is_active = False
        db.commit()
        db.refresh(db_school_site)
        return db_school_site
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

# Function to assign training levels to a school site
def assign_school_site_training_levels(db: Session, school_site_training_levels_input: school_site_training_level_schemas.SchoolSiteTrainingLevelInput):
   
    try:
        # Check if the school site exists
        if not db.query(SchoolSiteModel).filter(SchoolSiteModel.id == school_site_training_levels_input.school_site_id).first():
            raise HTTPException(status_code=404, detail="SchoolSite not found")

        # Fetch the provided training levels
        training_levels = db.query(TrainingLevelModel).filter(
            TrainingLevelModel.id.in_(school_site_training_levels_input.training_level_ids)
        ).all()

        if not training_levels:
            raise HTTPException(status_code=404, detail="No valid Training level found")

        # Assign the training levels to the school site
        db_school_site = db.query(SchoolSiteModel).filter(SchoolSiteModel.id == school_site_training_levels_input.school_site_id).first()
        db_school_site.training_levels = []  # Clear existing training levels
        db_school_site.training_levels.extend(training_levels)  # Add the new levels

        db.commit()
        return db_school_site
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Function to upload a logo for a school site
def upload_logo(db: Session, school_site_id: int, file: UploadFile = File(...)):
   
    try:
        # Check if the school site exists
        school_site = db.query(SchoolSiteModel).filter(SchoolSiteModel.id == school_site_id).first()

        if not school_site:
            raise HTTPException(status_code=404, detail="No valid SchoolSite found")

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
        
            # Update the school site record with the new logo location
            school_site.logo = unique_filename

        db.commit()
        db.refresh(school_site)
        return school_site
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

# Function to upload a signature for a school site
def upload_signature(db: Session, school_site_id: int, file: UploadFile = File(...)):
   
    try:
        # Check if the school site exists
        school_site = db.query(SchoolSiteModel).filter(SchoolSiteModel.id == school_site_id).first()

        if not school_site:
            raise HTTPException(status_code=404, detail="No valid SchoolSite found")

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
        
            # Update the school site record with the new signature location
            school_site.signature = unique_filename

        db.commit()
        db.refresh(school_site)
        return school_site
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    
    
# Function to update a signature for a school site
def update_signature(db: Session, school_site_id: int, signature: str):
   
    try:
        # Check if the school site exists
        school_site = db.query(SchoolSiteModel).filter(SchoolSiteModel.id == school_site_id).first()

        if not school_site:
            raise HTTPException(status_code=404, detail="No valid SchoolSite found")

     
        
        # Update the school site record with the new signature location
        school_site.signature = signature

        db.commit()
        db.refresh(school_site)
        return school_site
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    

def get_logo(db: Session, file_name: str):
    file_path = os.path.join(settings.UPLOAD_DIRECTORY, file_name)
    
    # Check if file exists
    if not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="Profile picture not found")

    # Return the school site logo as a file response
    return FileResponse(file_path, media_type="image/jpeg", filename=file_name)

def get_signature(db: Session, file_name: str):
    file_path = os.path.join(settings.UPLOAD_DIRECTORY, file_name)
    
    # Check if file exists
    if not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="Profile picture not found")

    # Return the profile picture as a file response
    return FileResponse(file_path, media_type="image/jpeg", filename=file_name)

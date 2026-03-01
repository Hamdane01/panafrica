from sqlalchemy.orm import Session,joinedload
from sqlalchemy import and_, String, cast
from app.models.v1.filiere import Filiere as FiliereModel
from app.models.v1.permissions_category import PermissionsCategoryEnum
from app.schemas.v1 import user as user_schemas
from app.schemas.v1 import filiere_school_site_session as filiere_school_site_session_schemas
from app.schemas.v1 import filiere_school_site_access_condition as filiere_school_site_access_condition_schemas
from fastapi import HTTPException
from app.models.v1.school import School as SchoolModel
from app.models.v1.school_site import SchoolSite as SchoolSiteModel
from app.models.v1.access_condition import AccessCondition as AccessConditionModel
from app.models.v1.training_level import TrainingLevel as TrainingLevelModel
from app.models.v1.diploma_type import DiplomaType as DiplomaTypeModel
from app.models.v1.student_filiere import StudentFiliere as StudentFiliereModel

from app.models.v1.filiere_school_site_session import FiliereSchoolSiteSession as FiliereSchoolSiteSessionModel
from app.models.v1.filiere_school_site_access_condition import filiere_school_site_access_conditions as FiliereSchoolSiteAccessConditionModel
from app.models.v1.setting import Setting as SettingModel
from app.models.v1.session import Session as SessionModel
from app.utils.helpers import filiere_code_exists
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.utils.helpers import user_has_role


def search_filiere_school_sites(db: Session, search_filiere_school_site: filiere_school_site_session_schemas.SearchFiliereSchoolSitesInput, skip: int, limit: int, current_user: user_schemas.User = None):
    
    try:
        # Fetch the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found") 

        # Start building the query
        query = db.query(FiliereSchoolSiteSessionModel).join(FiliereModel).join(FiliereModel.training_level).join(SchoolSiteModel).join(SchoolSiteModel.school).outerjoin(DiplomaTypeModel).filter(
            (FiliereModel.name.ilike(f"%{search_filiere_school_site.search}%")) |            
            (FiliereModel.code.ilike(f"%{search_filiere_school_site.search}%")) |            
            (cast(FiliereSchoolSiteSessionModel.tuition_fee, String).ilike(f"%{search_filiere_school_site.search}%")) |            
            (cast(FiliereSchoolSiteSessionModel.available_seats, String).ilike(f"%{search_filiere_school_site.search}%")) |
            (SchoolSiteModel.name.ilike(f"%{search_filiere_school_site.search}%")) |            
            (SchoolSiteModel.emails.any(f"%{search_filiere_school_site.search}%")) | 
            (SchoolSiteModel.phones.any(f"%{search_filiere_school_site.search}%")) | 
            (SchoolSiteModel.website.ilike(f"%{search_filiere_school_site.search}%")) | 
            (SchoolSiteModel.address.ilike(f"%{search_filiere_school_site.search}%")) | 
            (DiplomaTypeModel.name.ilike(f"%{search_filiere_school_site.search}%"))
        )

        # Apply filters based on search criteria
        if search_filiere_school_site.school_site_id:
            query = query.filter(SchoolSiteModel.id == search_filiere_school_site.school_site_id)
            
        if search_filiere_school_site.filiere_id:
            query = query.filter(FiliereModel.id == search_filiere_school_site.filiere_id)

        if search_filiere_school_site.training_type:
            query = query.filter(FiliereSchoolSiteSessionModel.training_type == search_filiere_school_site.training_type)

        if search_filiere_school_site.diploma_type_id:
            query = query.filter(FiliereSchoolSiteSessionModel.diploma_type_id == search_filiere_school_site.diploma_type_id)

        if search_filiere_school_site.type:
            query = query.filter(SchoolModel.type == search_filiere_school_site.type)

        if search_filiere_school_site.country_id:
            query = query.filter(SchoolSiteModel.country_id == search_filiere_school_site.country_id)

        if search_filiere_school_site.city_id:
            query = query.filter(SchoolSiteModel.city_id == search_filiere_school_site.city_id)

        if search_filiere_school_site.school_id:
            query = query.filter(SchoolSiteModel.school_id == search_filiere_school_site.school_id)

        if search_filiere_school_site.formation_duration:
            query = query.filter(FiliereModel.formation_duration == search_filiere_school_site.formation_duration)

        if search_filiere_school_site.domain_id:
            query = query.filter(FiliereModel.domain_id == search_filiere_school_site.domain_id)

        if search_filiere_school_site.training_level_id:
            query = query.filter(FiliereModel.training_level_id == search_filiere_school_site.training_level_id)

        if search_filiere_school_site.min_education_level:
            query = query.filter(TrainingLevelModel.min_education_level_id == search_filiere_school_site.min_education_level)

       

        # Additional filters for session and active school_sites
        query = query.filter(FiliereSchoolSiteSessionModel.session_id == setting.session_id).filter(SchoolSiteModel.is_active == True)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        
        if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
            query=query.filter(SchoolSiteModel.school_id==current_user.school_id)


        # Apply pagination
        filieres = query.all()
        return filieres  # Return the list of filieres
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception
    
    
def search_all_filiere_school_sites(db: Session, search_filiere_school_site: filiere_school_site_session_schemas.SearchFiliereSchoolSitesInput, skip: int, limit: int):
    
    try:
        # Fetch the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found") 

        # Start building the query
        query = db.query(FiliereSchoolSiteSessionModel).join(FiliereModel).join(FiliereModel.training_level).join(SchoolSiteModel).join(SchoolSiteModel.school).outerjoin(DiplomaTypeModel).filter(
            (FiliereModel.name.ilike(f"%{search_filiere_school_site.search}%")) |            
            (FiliereModel.code.ilike(f"%{search_filiere_school_site.search}%")) |            
            (cast(FiliereSchoolSiteSessionModel.tuition_fee, String).ilike(f"%{search_filiere_school_site.search}%")) |            
            (cast(FiliereSchoolSiteSessionModel.available_seats, String).ilike(f"%{search_filiere_school_site.search}%")) |
            (SchoolSiteModel.name.ilike(f"%{search_filiere_school_site.search}%")) |            
            (SchoolSiteModel.emails.any(f"%{search_filiere_school_site.search}%")) | 
            (SchoolSiteModel.phones.any(f"%{search_filiere_school_site.search}%")) | 
            (SchoolSiteModel.website.ilike(f"%{search_filiere_school_site.search}%")) | 
            (SchoolSiteModel.address.ilike(f"%{search_filiere_school_site.search}%")) | 
            (DiplomaTypeModel.name.ilike(f"%{search_filiere_school_site.search}%"))
        )

        # Apply filters based on search criteria
        if search_filiere_school_site.school_site_id:
            query = query.filter(SchoolSiteModel.id == search_filiere_school_site.school_site_id)

        if search_filiere_school_site.training_type:
            query = query.filter(FiliereSchoolSiteSessionModel.training_type == search_filiere_school_site.training_type)

        if search_filiere_school_site.diploma_type_id:
            query = query.filter(FiliereSchoolSiteSessionModel.diploma_type_id == search_filiere_school_site.diploma_type_id)

        if search_filiere_school_site.type:
            query = query.filter(SchoolModel.type == search_filiere_school_site.type)

        if search_filiere_school_site.country_id:
            query = query.filter(SchoolSiteModel.country_id == search_filiere_school_site.country_id)

        if search_filiere_school_site.city_id:
            query = query.filter(SchoolSiteModel.city_id == search_filiere_school_site.city_id)

        if search_filiere_school_site.school_id:
            query = query.filter(SchoolSiteModel.school_id == search_filiere_school_site.school_id)

        if search_filiere_school_site.formation_duration:
            query = query.filter(FiliereModel.formation_duration == search_filiere_school_site.formation_duration)

        if search_filiere_school_site.domain_id:
            query = query.filter(FiliereModel.domain_id == search_filiere_school_site.domain_id)

        if search_filiere_school_site.training_level_id:
            query = query.filter(FiliereModel.training_level_id == search_filiere_school_site.training_level_id)

        if search_filiere_school_site.min_education_level:
            query = query.filter(TrainingLevelModel.min_education_level_id == search_filiere_school_site.min_education_level)

       

        # Additional filters for session and active school_sites
        query = query.filter(FiliereSchoolSiteSessionModel.session_id == setting.session_id).filter(FiliereSchoolSiteSessionModel.is_active == True).filter(SchoolSiteModel.is_active == True)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        # Apply pagination
        filieres = query.all()
        return filieres  # Return the list of filieres
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception



def assign_filiere_to_school_sites(db: Session, filiere_school_site_session: filiere_school_site_session_schemas.FiliereSchoolSiteSessionInput, current_user: user_schemas.User = None):
    
    try:
        # Check if the Filiere exists
        if not db.query(FiliereModel).filter(FiliereModel.id == filiere_school_site_session.filiere_id).first():
            raise HTTPException(status_code=404, detail="Filiere not found")

        # Validate provided school site IDs
        if filiere_school_site_session.school_site_ids:
            school_sites = db.query(SchoolSiteModel).filter(SchoolSiteModel.id.in_(filiere_school_site_session.school_site_ids)).all()
            if not school_sites:
                raise HTTPException(status_code=404, detail="No valid School site found")

        # Validate provided access condition IDs
        if filiere_school_site_session.access_condition_ids:
            access_conditions = db.query(AccessConditionModel).filter(AccessConditionModel.id.in_(filiere_school_site_session.access_condition_ids)).all()
            if not access_conditions:
                raise HTTPException(status_code=404, detail="No valid Access Condition found")

        # Retrieve the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Retrieve the Filiere
        db_filiere = db.query(FiliereModel).filter(FiliereModel.id == filiere_school_site_session.filiere_id).first()

        # Iterate over each school_site_id and create or update a FiliereSchoolSiteSession entry
        if filiere_school_site_session.school_site_ids:
            for school_site_id in filiere_school_site_session.school_site_ids:
                db_school_site =db.query(SchoolSiteModel).filter(SchoolSiteModel.id == school_site_id).first()
                if db_school_site:
                    db_filiere_school_site_session = db.query(FiliereSchoolSiteSessionModel).filter_by(
                        filiere_id=db_filiere.id,
                        session_id=setting.session_id,
                        school_site_id=school_site_id
                    ).first()

                    if db_filiere_school_site_session:
                        # Update the existing entry
                        db_filiere_school_site_session.filiere_id = db_filiere.id
                        db_filiere_school_site_session.session_id = setting.session_id
                        db_filiere_school_site_session.school_site_id = school_site_id
                        db_filiere_school_site_session.admission_deadline=filiere_school_site_session.admission_deadline
                        db_filiere_school_site_session.available_seats=filiere_school_site_session.available_seats
                        db_filiere_school_site_session.start_date=filiere_school_site_session.start_date
                        db_filiere_school_site_session.tuition_fee=filiere_school_site_session.tuition_fee
                        db_filiere_school_site_session.training_type=filiere_school_site_session.training_type
                        db_filiere_school_site_session.is_double_diploma=filiere_school_site_session.is_double_diploma,
                        db_filiere_school_site_session.double_diploma_partner=filiere_school_site_session.double_diploma_partner
                        db_filiere_school_site_session.is_concours_enabled=filiere_school_site_session.is_concours_enabled
                        db_filiere_school_site_session.date_concours=filiere_school_site_session.date_concours
                        db_filiere_school_site_session.diploma_type_id=filiere_school_site_session.diploma_type_id


                    else:
                        # Add a new entry
                        db_filiere_school_site_session = FiliereSchoolSiteSessionModel(
                            filiere_id=db_filiere.id,
                            session_id=setting.session_id,
                            school_site_id=school_site_id,
                            admission_deadline=filiere_school_site_session.admission_deadline,
                            available_seats=filiere_school_site_session.available_seats,
                            start_date=filiere_school_site_session.start_date,
                            tuition_fee=filiere_school_site_session.tuition_fee,
                            training_type=filiere_school_site_session.training_type,
                            is_double_diploma=filiere_school_site_session.is_double_diploma,
                            double_diploma_partner=filiere_school_site_session.double_diploma_partner,
                            is_concours_enabled=filiere_school_site_session.is_concours_enabled,
                            date_concours=filiere_school_site_session.date_concours,
                            diploma_type_id=filiere_school_site_session.diploma_type_id
                        )
                        db.add(db_filiere_school_site_session)

                    db.commit()
                    db.refresh(db_filiere_school_site_session)

                    # Update access conditions
                    if filiere_school_site_session.access_condition_ids:
                        db_filiere_school_site_session.access_conditions = []
                        db_filiere_school_site_session.access_conditions.extend(access_conditions)
                        db.commit()

            # Delete any FiliereSchoolSiteSession entries not in the updated school_site_ids
           

            if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
                                 
                filiere_school_site_sessions_to_delete = db.query(FiliereSchoolSiteSessionModel).join(SchoolSiteModel).filter(
                    FiliereSchoolSiteSessionModel.filiere_id == db_filiere.id,
                    FiliereSchoolSiteSessionModel.session_id == setting.session_id,
                    SchoolSiteModel.school_id==current_user.school_id,
                    ~FiliereSchoolSiteSessionModel.school_site_id.in_(filiere_school_site_session.school_site_ids)
                    ).all()
            else:
                filiere_school_site_sessions_to_delete = db.query(FiliereSchoolSiteSessionModel).filter(
                    FiliereSchoolSiteSessionModel.filiere_id == db_filiere.id,
                    FiliereSchoolSiteSessionModel.session_id == setting.session_id,
                    ~FiliereSchoolSiteSessionModel.school_site_id.in_(filiere_school_site_session.school_site_ids)
                    ).all()


            for filiere_school_site_session_to_delete in filiere_school_site_sessions_to_delete:
                # Check if the session is referenced in any other table
                is_referenced = db.query(FiliereSchoolSiteAccessConditionModel).filter(
                    FiliereSchoolSiteAccessConditionModel.c.filiere_school_site_session_id == filiere_school_site_session_to_delete.id
                ).first()

                if not is_referenced:
                    db.delete(filiere_school_site_session_to_delete)

        # Update school site names in the FiliereSchoolSiteSession entries
        # for filiere_school_site_session in db_filiere.filiere_school_site_sessions:
        #     if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
        #         school_site =db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session.school_site_id,SchoolSiteModel.school_id==current_user.school_id).first()
        #     else:
        #         school_site =db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session.school_site_id).first()
        #     if school_site and filiere_school_site_session.session_id==setting.session_id:
        #         filiere_school_site_session.school_site_name = school_site.name  # Safely handle school site name assignment

        return db_filiere

    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception


def assign_filiere_school_sites_to_access_conditions(db: Session, filiere_school_site_access_condition: filiere_school_site_access_condition_schemas.FiliereSchoolSiteAccessConditionInput, current_user: user_schemas.User = None):
   
    try:
        # Check if the Filiere school site session exists
        if not db.query(FiliereSchoolSiteSessionModel).filter(FiliereSchoolSiteSessionModel.id == filiere_school_site_access_condition.filiere_school_site_session_id).first():
            raise HTTPException(status_code=404, detail="Filiere School Site not found")
        
        # Validate provided access condition IDs
        if filiere_school_site_access_condition.access_condition_ids:
            access_conditions = db.query(AccessConditionModel).filter(AccessConditionModel.id.in_(filiere_school_site_access_condition.access_condition_ids)).all()
            if not access_conditions:
                raise HTTPException(status_code=404, detail="No valid Access Condition found")

        # Retrieve the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Retrieve the Filiere associated with the Filiere school site session
        db_filiere = db.query(FiliereModel).join(FiliereSchoolSiteSessionModel).filter(FiliereSchoolSiteSessionModel.id == filiere_school_site_access_condition.filiere_school_site_session_id).first()

        # Retrieve the Filiere school site session
        db_filiere_school_site_session = db.query(FiliereSchoolSiteSessionModel).filter(FiliereSchoolSiteSessionModel.id == filiere_school_site_access_condition.filiere_school_site_session_id).first()

        # Update access conditions if provided
        if filiere_school_site_access_condition.access_condition_ids:
            db_filiere_school_site_session.access_conditions = []
            db_filiere_school_site_session.access_conditions.extend(access_conditions)
            db.commit()  # Commit changes to the database

        # Update school site namesin the Filiere school site session entries
        # for filiere_school_site_session in db_filiere.filiere_school_site_sessions:
        #     if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
        #         school_site =db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session.school_site_id,SchoolSiteModel.school_id==current_user.school_id).first()
        #     else:
        #         school_site =db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session.school_site_id).first()
        #     if school_site and filiere_school_site_session.session_id==setting.session_id:
        #         filiere_school_site_session.school_site_name = school_site.name  # Safely handle school site name assignment

        return db_filiere  # Return the updated Filiere object

    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception


def update_filiere_school_site(db: Session, filiere_school_site_session: filiere_school_site_session_schemas.FiliereSchoolSiteSessionUpdate, current_user: user_schemas.User = None):
   
    try:
        # Check if the Filiere school site session exists
        if not db.query(FiliereSchoolSiteSessionModel).filter(FiliereSchoolSiteSessionModel.id == filiere_school_site_session.id).first():
            raise HTTPException(status_code=404, detail="Filiere School Site not found")
        
        if filiere_school_site_session.is_double_diploma:
            if not  filiere_school_site_session.double_diploma_partner:
                raise HTTPException(status_code=404, detail="Double Diploma partner is required")
            
        if filiere_school_site_session.is_concours_enabled:
            if not  filiere_school_site_session.date_concours:
                raise HTTPException(status_code=404, detail="Concours Date is required")
        
        # Validate provided access condition IDs
        if filiere_school_site_session.access_condition_ids:
            access_conditions = db.query(AccessConditionModel).filter(AccessConditionModel.id.in_(filiere_school_site_session.access_condition_ids)).all()
            if not access_conditions:
                raise HTTPException(status_code=404, detail="No valid Access Condition found")

        # Retrieve the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Retrieve the Filiere associated with the Filiere school site session
        db_filiere = db.query(FiliereModel).join(FiliereSchoolSiteSessionModel).filter(FiliereSchoolSiteSessionModel.id == filiere_school_site_session.id).first()

        # Retrieve the Filiere school site session
        db_filiere_school_site_session = db.query(FiliereSchoolSiteSessionModel).filter(FiliereSchoolSiteSessionModel.id == filiere_school_site_session.id).first()

        db_filiere_school_site_session.admission_deadline=filiere_school_site_session.admission_deadline
        db_filiere_school_site_session.available_seats=filiere_school_site_session.available_seats
        db_filiere_school_site_session.start_date=filiere_school_site_session.start_date
        db_filiere_school_site_session.tuition_fee=filiere_school_site_session.tuition_fee
        db_filiere_school_site_session.training_type=filiere_school_site_session.training_type
        db_filiere_school_site_session.is_double_diploma=filiere_school_site_session.is_double_diploma
        db_filiere_school_site_session.double_diploma_partner=filiere_school_site_session.double_diploma_partner
        db_filiere_school_site_session.is_concours_enabled=filiere_school_site_session.is_concours_enabled
        db_filiere_school_site_session.date_concours=filiere_school_site_session.date_concours
        db_filiere_school_site_session.diploma_type_id=filiere_school_site_session.diploma_type_id
        
        db.commit()  # Commit the new FiliereSchoolSiteSession to the database
        db.refresh(db_filiere_school_site_session)  # Refresh to get the updated data

        # Update access conditions if provided
        if filiere_school_site_session.access_condition_ids:
            db_filiere_school_site_session.access_conditions = []
            db_filiere_school_site_session.access_conditions.extend(access_conditions)
            db.commit()  # Commit changes to the database

        # Update school site namesin the Filiere school site session entries
        # for filiere_school_site_session in db_filiere.filiere_school_site_sessions:
        #     if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
        #         school_site =db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session.school_site_id,SchoolSiteModel.school_id==current_user.school_id).first()
        #     else:
        #         school_site =db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session.school_site_id).first()
        #     if school_site and filiere_school_site_session.session_id==setting.session_id:
        #         filiere_school_site_session.school_site_name = school_site.name  # Safely handle school site name assignment

        return db_filiere_school_site_session  # Return the updated Filiere School object

    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception


def delete_filiere_school_site_session(db: Session, filiere_school_site_session_id: int, current_user: user_schemas.User = None):
   
    try:

         # Retrieve the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

            
        # Check if the Filiere school site session exists
        filiere_school_site_session = db.query(FiliereSchoolSiteSessionModel).filter_by(id=filiere_school_site_session_id).first()
        filiere = db.query(FiliereModel).filter_by(id=filiere_school_site_session.filiere_id).first()

        if not filiere:
            raise HTTPException(status_code=404, detail="Filiere not found")
        
        if not filiere_school_site_session:
            raise HTTPException(status_code=404, detail="Filiere not found")
        
        # Check if the Filiere is referenced in any other table
        is_referenced = (
            db.query(StudentFiliereModel).filter(StudentFiliereModel.filiere_school_site_session_id == filiere_school_site_session.id).first()
        )

        if is_referenced:
            raise HTTPException(status_code=400, detail="Filiere is referenced in other records and cannot be deleted")

        
        # Perform the deletion
        db.delete(filiere_school_site_session)

        db.commit()
         # Iterate over related FiliereSchoolSiteSession records
        # for filiere_school_site_session in filiere.filiere_school_site_sessions:
        #     if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
        #         school_site =db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session.school_site_id,SchoolSiteModel.school_id==current_user.school_id).first()
        #     else:
        #         school_site =db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session.school_site_id).first()
        #     if school_site and filiere_school_site_session.session_id==setting.session_id:
        #         filiere_school_site_session.school_site_name = school_site.name  # Safely handle school site name assignment

        return filiere
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception



def import_filiere_school_sites(db: Session, with_access_controls: bool, current_user: user_schemas.User = None):
    
    try:
        # Retrieve the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Get the current academic session
        current_session = db.query(SessionModel).filter(SessionModel.id == setting.session_id).first()

        # Split the current school year (e.g., '2023-2024')
        start_year, end_year = map(int, current_session.name.split('-'))

        # previous school year
        previous_session = f"{start_year - 1}-{end_year - 1}"
        old_session = db.query(SessionModel).filter(SessionModel.name == previous_session).first()
        if not old_session:
            raise HTTPException(status_code=404, detail="No Old session found")

        # Retrieve all Filiere school site sessions for the previous year
        if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
            all_old_filiere_school_site_sessions = db.query(FiliereSchoolSiteSessionModel).join(SchoolSiteModel).filter(SchoolSiteModel.school_id==current_user.school_id).filter(FiliereSchoolSiteSessionModel.session_id == old_session.id).all()

        else:
            all_old_filiere_school_site_sessions = db.query(FiliereSchoolSiteSessionModel).filter(FiliereSchoolSiteSessionModel.session_id == old_session.id).all()

        for old_filiere_school_site_session in all_old_filiere_school_site_sessions:
            # Check if the Filiere school site session already exists in the current session
            filiere_school_site_session = db.query(FiliereSchoolSiteSessionModel).filter(
                FiliereSchoolSiteSessionModel.filiere_id == old_filiere_school_site_session.filiere_id,
                FiliereSchoolSiteSessionModel.school_site_id == old_filiere_school_site_session.school_site_id,
                FiliereSchoolSiteSessionModel.session_id == current_session.id
            ).first()

            if filiere_school_site_session:
                # Update the existing entry
                filiere_school_site_session.session_id = setting.session_id
            else:
                # Create a new entry
                filiere_school_site_session = FiliereSchoolSiteSessionModel(
                    filiere_id=old_filiere_school_site_session.filiere_id,
                    session_id=setting.session_id,
                    school_site_id=old_filiere_school_site_session.school_site_id,
                    training_type =old_filiere_school_site_session.training_type,
                    is_double_diploma=old_filiere_school_site_session.is_double_diploma,
                    double_diploma_partner=old_filiere_school_site_session.double_diploma_partner,
                    diploma_type_id=old_filiere_school_site_session.diploma_type_id,
                    
                )
                db.add(filiere_school_site_session)

            db.commit()  # Commit the changes to the database
            db.refresh(filiere_school_site_session)  # Refresh the session object

            if with_access_controls:
                # Add access conditions from the old session to the current session
                filiere_school_site_session.access_conditions = []
                filiere_school_site_session.access_conditions.extend(old_filiere_school_site_session.access_conditions)
                db.commit()  # Commit access condition updates

        # Retrieve all Filiere objects associated with the current session
        filieres = db.query(FiliereModel).join(FiliereSchoolSiteSessionModel).filter(
            FiliereSchoolSiteSessionModel.session_id == setting.session_id,
            FiliereSchoolSiteSessionModel.school_site_id != None
        ).all()

        # Update the school site names for each Filiere school site session
        # for filiere in filieres:
        #     for filiere_school_site_session in filiere.filiere_school_site_sessions:
        #         if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
        #             school_site =db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session.school_site_id,SchoolSiteModel.school_id==current_user.school_id).first()
        #         else:
        #             school_site =db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session.school_site_id).first()
        #         if school_site and filiere_school_site_session.session_id==setting.session_id:
        #             filiere_school_site_session.school_site_name = school_site.name  # Safely handle school site name assignment

        return filieres  # Return the list of Filiere objects

    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the transaction on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception

def activate_filiere_school_site_session(db: Session, filiere_school_site_session_id: int):

    #Activates a filiere school site by setting its `is_active` status to True.

    try:
        # Check if the school site exists
        if not db.query(FiliereSchoolSiteSessionModel).filter(FiliereSchoolSiteSessionModel.id == filiere_school_site_session_id).first():
            raise HTTPException(status_code=404, detail="Filiere not found")

        # Activate the filiere school site
        db_filiere_school_site_session = db.query(FiliereSchoolSiteSessionModel).filter(FiliereSchoolSiteSessionModel.id == filiere_school_site_session_id).first()
        db_filiere_school_site_session.is_active = True
        db.commit()
        db.refresh(db_filiere_school_site_session)
        return db_filiere_school_site_session
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def disactivate_filiere_school_site_session(db: Session, filiere_school_site_session_id: int):

    #Deactivates a filiere school site by setting its `is_active` status to False.

    try:
        # Check if the filiere school site exists
        if not db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session_id).first():
            raise HTTPException(status_code=404, detail="Filiere not found")

        # Deactivate the filiere school site
        db_filiere_school_site_session = db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session_id).first()
        db_filiere_school_site_session.is_active = False
        db.commit()
        db.refresh(db_filiere_school_site_session)
        return db_filiere_school_site_session
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


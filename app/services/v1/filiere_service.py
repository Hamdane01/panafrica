from sqlalchemy.orm import Session,joinedload
from sqlalchemy import and_
from app.models.v1.filiere import Filiere as FiliereModel
from app.schemas.v1 import filiere as filiere_schemas
from app.schemas.v1 import user as user_schemas
from app.schemas.v1 import filiere_school_site_session as filiere_school_site_session_schemas
from app.schemas.v1 import filiere_school_site_access_condition as filiere_school_site_access_condition_schemas
from fastapi import HTTPException
from app.models.v1.domain import Domain as DomainModel
from app.models.v1.school_site import SchoolSite as SchoolSiteModel
from app.models.v1.access_condition import AccessCondition as AccessConditionModel
from app.models.v1.training_level import TrainingLevel as TrainingLevelModel
from app.models.v1.student_session import StudentSession as StudentSessionModel
from app.models.v1.student_filiere import StudentFiliere as StudentFiliereModel
from app.models.v1.filiere_school_site_session import FiliereSchoolSiteSession as FiliereSchoolSiteSessionModel
from app.models.v1.filiere_school_site_access_condition import filiere_school_site_access_conditions as FiliereSchoolSiteAccessConditionModel
from app.models.v1.setting import Setting as SettingModel
from app.models.v1.session import Session as SessionModel
from app.schemas.v1.permission import PermissionsCategoryEnum
from app.utils.helpers import filiere_code_exists
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.utils.helpers import user_has_role


def create_filiere(db: Session, filiere: filiere_schemas.FiliereInput, current_user: user_schemas.User = None):
    
    try:
        # Check if the Filiere code already exists
        if filiere_code_exists(db, filiere.code):
            raise HTTPException(status_code=400, detail="Filiere already exists.")

        # Validate the domain
        domain = db.query(DomainModel).filter(DomainModel.id == filiere.domain_id).first()
        if not domain:
            raise HTTPException(status_code=404, detail="No valid Domain found")

        # Validate the training level
        training_level = db.query(TrainingLevelModel).filter(TrainingLevelModel.id == filiere.training_level_id).first()
        if not training_level:
            raise HTTPException(status_code=404, detail="No valid Training Level found")

        # Validate session settings
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Validate school_sites if provided
        if filiere.school_site_ids:
            school_sites = db.query(SchoolSiteModel).filter(SchoolSiteModel.id.in_(filiere.school_site_ids)).all()
            if not school_sites:
                raise HTTPException(status_code=404, detail="No valid School site found")

        # Validate access conditions if provided
        if filiere.access_condition_ids:
            access_conditions = db.query(AccessConditionModel).filter(AccessConditionModel.id.in_(filiere.access_condition_ids)).all()
            if not access_conditions:
                raise HTTPException(status_code=404, detail="No valid Access Condition found")

        # Create the new Filiere
        db_filiere = FiliereModel(
            name=filiere.name,
            code=filiere.code,
            training_type=filiere.training_type,
            formation_duration=filiere.formation_duration,
            domain_id=filiere.domain_id,
            training_level_id=filiere.training_level_id,
            created_by_id=current_user.id
        )
        db.add(db_filiere)
        db.commit()  # Commit the new Filiere to the database
        db.refresh(db_filiere)  # Refresh to get the updated data

        # Handle school_sites for the Filiere
        if filiere.school_site_ids:
            for school_site_id in filiere.school_site_ids:
                db_school_site =db.query(SchoolSiteModel).filter(SchoolSiteModel.id == school_site_id).first()
                if db_school_site:
                    # Create a new FiliereSchoolSiteSession entry
                    db_filiere_school_site_session = FiliereSchoolSiteSessionModel(
                        filiere_id=db_filiere.id,
                        school_site_id=school_site_id,
                        session_id=setting.session_id,
                        admission_deadline=filiere.admission_deadline,
                        available_seats=filiere.available_seats,
                        start_date=filiere.start_date,
                        tuition_fee=filiere.tuition_fee,
                        training_type=filiere.training_type,
                        is_double_diploma=filiere.is_double_diploma,
                        double_diploma_partner=filiere.double_diploma_partner,
                        is_concours_enabled=filiere.is_concours_enabled,
                        date_concours=filiere.date_concours,
                        diploma_type_id=filiere.diploma_type_id
                    )
                    db.add(db_filiere_school_site_session)
                    db.commit()  # Commit the new FiliereSchoolSiteSession to the database
                    db.refresh(db_filiere_school_site_session)  # Refresh to get the updated data

                    # Add access conditions to the FiliereSchoolSiteSession
                    if filiere.access_condition_ids:
                        db_filiere_school_site_session.access_conditions = []
                        db_filiere_school_site_session.access_conditions.extend(access_conditions)
                        db.commit()  # Commit changes

        # Assign school site names to each FiliereSchoolSiteSession
        # for filiere_school_site_session in db_filiere.filiere_school_site_sessions:
        #     if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
        #         school_site = db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session.school_site_id,SchoolSiteModel.school_id==current_user.school_id).first()
        #     else:
        #         school_site = db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session.school_site_id).first()
        #     if school_site and filiere_school_site_session.session_id==setting.session_id:
        #         filiere_school_site_session.school_site_name = school_site.name  # Safely handle school site name assignment

        return db_filiere  # Return the created Filiere
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception

def get_filieres(db: Session, skip: int, limit: int):
    
    try:

        # Fetch the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")
        
        # Retrieve the filieres with pagination

        query = db.query(FiliereModel)

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        filieres = query.all()

        # Assign school site names to each FiliereSchoolSiteSession
        # for filiere in filieres:
        #     for filiere_school_site_session in filiere.filiere_school_site_sessions:
        #         """ if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
        #             school_site = db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session.school_site_id,SchoolSiteModel.school_id==current_user.school_id).first()
        #         else: """
        #         school_site = db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session.school_site_id).first()
        #         if school_site and filiere_school_site_session.session_id==setting.session_id:
        #             filiere_school_site_session.school_site_name = school_site.name  # Safely handle school site name assignment

        return filieres  # Return the list of filieres
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception


def get_filieres_assigned_school_sites(db: Session, search:str, skip: int, limit: int, current_user: user_schemas.User = None):
   
    try:
        # Fetch the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Retrieve filieres that are associated with active school_sites for the current session

        query = (
            db.query(FiliereModel)
            .join(
                FiliereSchoolSiteSessionModel,
                and_(
                    FiliereSchoolSiteSessionModel.filiere_id == FiliereModel.id,
                    FiliereSchoolSiteSessionModel.session_id == setting.session_id,
                    FiliereSchoolSiteSessionModel.school_site_id != None
                )
            ).join(SchoolSiteModel,
                    and_( 
                       FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id,
                       SchoolSiteModel.is_active == True)
            )
        )
        
        if search:
            query=query.filter(
            (FiliereModel.name.ilike(f"%{search}%")) |            
            (FiliereModel.code.ilike(f"%{search}%"))
        )

        """  query = db.query(FiliereModel).join(FiliereSchoolSiteSessionModel).join(FiliereSchoolSiteSessionModel.school).filter(
            FiliereSchoolSiteSessionModel.session_id == setting.session_id
        ).filter(
            FiliereSchoolSiteSessionModel.school_site_id != None
        )"""

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
            query=query.filter(SchoolSiteModel.school_id==current_user.school_id)

        filieres = query.all()

        # Assign school site namesto each FiliereSchoolSiteSession
        # for filiere in filieres:
        #     for filiere_school_site_session in filiere.filiere_school_site_sessions:
        #         if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
        #             school_site =db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session.school_site_id,SchoolSiteModel.school_id==current_user.school_id).first()
        #         else:
        #             school_site =db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session.school_site_id).first()
        #         if school_site and filiere_school_site_session.session_id==setting.session_id:
        #             filiere_school_site_session.school_site_name = school_site.name  # Safely handle school site name assignment

        return filieres  # Return the list of filieres
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception


def search_filieres(db: Session, search_filiere: filiere_schemas.SearchFilieresInput, skip: int, limit: int, current_user: user_schemas.User = None):
    
    try:
        # Fetch the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found") 

        # Start building the query
        query = db.query(FiliereModel).filter(
            (FiliereModel.name.ilike(f"%{search_filiere.search}%")) |            
            (FiliereModel.code.ilike(f"%{search_filiere.search}%"))
        ).join(FiliereSchoolSiteSessionModel).join(FiliereSchoolSiteSessionModel.school_site).join(TrainingLevelModel).join(TrainingLevelModel.min_education_level).join(DomainModel)

        # Apply filters based on search criteria
        if search_filiere.school_site_id:
            query = query.filter(SchoolSiteModel.id == search_filiere.school_site_id)

        if search_filiere.type:
            query = query.filter(SchoolSiteModel.type == search_filiere.type)

        if search_filiere.country_id:
            query = query.filter(SchoolSiteModel.country_id == search_filiere.country_id)

        if search_filiere.city_id:
            query = query.filter(SchoolSiteModel.city_id == search_filiere.city_id)

        if search_filiere.school_id:
            query = query.filter(SchoolSiteModel.school_id == search_filiere.school_id)

        if search_filiere.training_type:
            query = query.filter(FiliereModel.training_type == search_filiere.training_type)

        if search_filiere.formation_duration:
            query = query.filter(FiliereModel.formation_duration == search_filiere.formation_duration)

        if search_filiere.domain_id:
            query = query.filter(FiliereModel.domain_id == search_filiere.domain_id)

        if search_filiere.training_level_id:
            query = query.filter(FiliereModel.training_level_id == search_filiere.training_level_id)

        if search_filiere.min_education_level:
            query = query.filter(TrainingLevelModel.min_education_level_id == search_filiere.min_education_level)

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


def get_filiere(db: Session, filiere_id: int, current_user: user_schemas.User = None):
   
    try:

        # Fetch the current session setting
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")
        
        # Query the Filiere by its ID
        db_filiere = db.query(FiliereModel).filter(FiliereModel.id == filiere_id).first()
        
        # Raise a 404 error if the Filiere is not found
        if db_filiere is None:
            raise HTTPException(status_code=404, detail="Filiere not found")

        # Iterate over related FiliereSchoolSiteSession records
        # for filiere_school_site_session in db_filiere.filiere_school_site_sessions:
        #     if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
        #         school_site =db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session.school_site_id,SchoolSiteModel.school_id==current_user.school_id).first()
        #     else:
        #         school_site =db.query(SchoolSiteModel).filter(SchoolSiteModel.id == filiere_school_site_session.school_site_id).first()
        #     if school_site and filiere_school_site_session.session_id==setting.session_id:
        #         filiere_school_site_session.school_site_name = school_site.name  # Safely handle school site name assignment
        
        return db_filiere  # Return the Filiere object
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception


def update_filiere(db: Session, filiere_id: int, filiere: filiere_schemas.FiliereInput, current_user: user_schemas.User = None):
    
    try:
        db_filiere = db.query(FiliereModel).filter(FiliereModel.id == filiere_id).first()

        # Check if the Filiere exists
        if not db_filiere:
            raise HTTPException(status_code=404, detail="Filiere not found")

        # Check if the Filiere code already exists, excluding the current Filiere
        if filiere_code_exists(db, filiere.code, exclude_id=filiere_id):
            raise HTTPException(status_code=400, detail="Filiere already exists.")

        # Validate domain and training level
        domain = db.query(DomainModel).filter(DomainModel.id == filiere.domain_id).first()
        training_level = db.query(TrainingLevelModel).filter(TrainingLevelModel.id == filiere.training_level_id).first()

        if not domain:
            raise HTTPException(status_code=404, detail="No valid Domain found")
        if not training_level:
            raise HTTPException(status_code=404, detail="No valid Training Level found")

        # Validate school_sites and access conditions if provided
        if filiere.school_site_ids:
            school_sites = db.query(SchoolSiteModel).filter(SchoolSiteModel.id.in_(filiere.school_site_ids)).all()
            if not school_sites:
                raise HTTPException(status_code=404, detail="No valid School site found")

        if filiere.access_condition_ids:
            access_conditions = db.query(AccessConditionModel).filter(AccessConditionModel.id.in_(filiere.access_condition_ids)).all()
            if not access_conditions:
                raise HTTPException(status_code=404, detail="No valid Access Condition found")

        # Check session settings
        setting = db.query(SettingModel).first()
        if not setting:
            raise HTTPException(status_code=404, detail="No session setting found")

        # Update the Filiere attributes
        
        db_filiere.name = filiere.name
        db_filiere.code = filiere.code
        db_filiere.training_type = filiere.training_type
        db_filiere.formation_duration = filiere.formation_duration
        db_filiere.domain_id = filiere.domain_id
        db_filiere.training_level_id = filiere.training_level_id

        db.commit()  # Commit the changes to the database
        db.refresh(db_filiere)  # Refresh the Filiere instance

        # Update or add school site sessions for the Filiere
        if filiere.school_site_ids:
            for school_site_id in filiere.school_site_ids:
                db_school_site =db.query(SchoolSiteModel).filter(SchoolSiteModel.id == school_site_id).first()
                if db_school_site:
                    # Check if a session already exists for the Filiere and school
                    db_filiere_school_site_session = db.query(FiliereSchoolSiteSessionModel).filter_by(
                        filiere_id=db_filiere.id,
                        session_id=setting.session_id,
                        school_site_id=school_site_id
                    ).first()

                    if db_filiere_school_site_session:
                        # Update the existing session
                        db_filiere_school_site_session.school_site_id = school_site_id
                    else:
                        # Add a new session
                        db_filiere_school_site_session = FiliereSchoolSiteSessionModel(
                            filiere_id=db_filiere.id,
                            session_id=setting.session_id,
                            school_site_id=school_site_id
                        )
                        db.add(db_filiere_school_site_session)

                    db.commit()
                    db.refresh(db_filiere_school_site_session)

                    # Handle access conditions for the Filiere school site session
                    if filiere.access_condition_ids:
                        db_filiere_school_site_session.access_conditions = []
                        db_filiere_school_site_session.access_conditions.extend(access_conditions)
                        db.commit()

            # Remove any school site sessions not included in the updated list
            filiere_school_site_sessions_to_delete = db.query(FiliereSchoolSiteSessionModel).filter(
                FiliereSchoolSiteSessionModel.filiere_id == db_filiere.id,
                FiliereSchoolSiteSessionModel.session_id == setting.session_id,
                ~FiliereSchoolSiteSessionModel.school_site_id.in_(filiere.school_site_ids)
            ).all()

            for filiere_school_site_session_to_delete in filiere_school_site_sessions_to_delete:
                # Check if the session is referenced in any other table
                is_referenced = db.query(FiliereSchoolSiteAccessConditionModel).filter(
                    FiliereSchoolSiteAccessConditionModel.c.filiere_school_site_session_id == filiere_school_site_session_to_delete.id
                ).first()

                if not is_referenced:
                    db.delete(filiere_school_site_session_to_delete)

        # Update the school site namesin the Filiere school site sessions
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


def delete_filiere(db: Session, filiere_id: int, current_user: user_schemas.User = None) -> bool:
   
    try:
        # Check if the Filiere exists
        filiere = db.query(FiliereModel).filter_by(id=filiere_id).first()
        if not filiere:
            raise HTTPException(status_code=404, detail="Filiere not found")

        # Check if the Filiere is referenced in any other table
        is_referenced = (
            db.query(StudentSessionModel).filter(StudentSessionModel.filiere_id == filiere_id).first() or
            db.query(FiliereSchoolSiteSessionModel).filter(FiliereSchoolSiteSessionModel.filiere_id == filiere_id).first()
        )

        if is_referenced:
            raise HTTPException(status_code=400, detail="Filiere is referenced in other records and cannot be deleted")

        if user_has_role(current_user, PermissionsCategoryEnum.SCHOOL_ADMIN):
            if filiere.created_by_id != current_user.id:                        
                raise HTTPException(status_code=400, detail="Filiere cannot be deleted")

        # Perform the deletion
        db.delete(filiere)
        db.commit()
        return True
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback the session on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise HTTP exception
    


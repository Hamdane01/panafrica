from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException
from app.models.v1.access_condition import AccessCondition as AccessConditionModel
from app.models.v1.access_condition import ConditionType
from app.schemas.v1 import access_condition as access_condition_schemas
from app.schemas.v1 import user as user_schemas
from app.models.v1.domain import Domain as DomainModel
from app.models.v1.education_level import EducationLevel as EducationLevelModel
from app.models.v1.access_condition_domain import (
    access_condition_domains as AccessConditionDomainModel,
)
from app.models.v1.filiere_school_site_session import (
    FiliereSchoolSiteSession as FiliereSchoolSiteSessionModel,
)
from app.models.v1.filiere_school_site_access_condition import (
    filiere_school_site_access_conditions as FiliereSchoolSiteAccessConditionModel,
)
from datetime import datetime

def create_access_condition(
    db: Session,
    access_condition: access_condition_schemas.AccessConditionInput,
    current_user: user_schemas.User = None,
):
    try:

        # If the condition is based on education level, validate it exists in the database
        if access_condition.condition_type == ConditionType.education_level:
            education_level = (
                db.query(EducationLevelModel)
                .filter(
                    EducationLevelModel.id == access_condition.min_education_level_id
                )
                .first()
            )
            if not education_level:
                raise HTTPException(
                    status_code=404, detail="No valid Education Level found"
                )

            # Query the database for an access condition by min_education_level_id
            db_access_condition = (
                db.query(AccessConditionModel)
                .filter(
                    AccessConditionModel.min_education_level_id
                    == access_condition.min_education_level_id
                )
                .filter(AccessConditionModel.created_by_id == current_user.id)
                .first()
            )

            # If access condition is found, raise a 404 error
            if db_access_condition:
                raise HTTPException(
                    status_code=404, detail="Access Condition Already Exist"
                )

        # If the condition is based on domain, ensure domains are provided and valid
        elif access_condition.condition_type == ConditionType.domain:
            if access_condition.domain_ids is None:
                raise ValueError("Domains cannot be None")
            domains = (
                db.query(DomainModel)
                .filter(DomainModel.id.in_(access_condition.domain_ids))
                .all()
            )
            if not domains:
                raise HTTPException(status_code=404, detail="No valid Domain found")

            # Assuming domains is a list of DomainModel instances, you need their ids
            domain_ids = [domain.id for domain in domains]

            # Query the database for an access condition by min_mention
            subquery = (
                db.query(AccessConditionDomainModel.c.access_condition_id)
                .join(DomainModel)
                .filter(DomainModel.id.in_(domain_ids))
                .group_by(AccessConditionDomainModel.c.access_condition_id)
                .having(func.count(DomainModel.id) == len(domain_ids))
                .subquery()
            )

            db_access_condition = (
                db.query(AccessConditionModel)
                .filter(AccessConditionModel.id.in_(subquery))
                .filter(AccessConditionModel.created_by_id == current_user.id)
                .first()
            )

            # If access condition is found, raise a 404 error
            if db_access_condition:
                raise HTTPException(
                    status_code=404, detail="Access Condition Already Exist"
                )

        # If the condition is based on mention, validate the mention is provided
        elif access_condition.condition_type == ConditionType.mention:
            if access_condition.min_mention is None:
                raise ValueError("Mention cannot be None")

            # Query the database for an access condition by min_mention
            db_access_condition = (
                db.query(AccessConditionModel)
                .filter(
                    AccessConditionModel.min_mention == access_condition.min_mention
                )
                .filter(AccessConditionModel.created_by_id == current_user.id)
                .first()
            )

            # If access condition is found, raise a 404 error
            if db_access_condition:
                raise HTTPException(
                    status_code=404, detail="Access Condition Already Exist"
                )

        # If the condition is based on mark, validate the mark is provided
        elif access_condition.condition_type == ConditionType.mark:
            if access_condition.min_mark is None:
                raise ValueError("Mark cannot be None")

            # Query the database for an access condition by min_mark
            db_access_condition = (
                db.query(AccessConditionModel)
                .filter(AccessConditionModel.min_mark == access_condition.min_mark)
                .filter(AccessConditionModel.created_by_id == current_user.id)
                .first()
            )

            # If access condition is found, raise a 404 error
            if db_access_condition:
                raise HTTPException(
                    status_code=404, detail="Access Condition Already Exist"
                )

        # If the condition is based on graduation year, validate it is not in the future
        elif access_condition.condition_type == ConditionType.graduation_year:
            current_year = datetime.now().year
            if (
                access_condition.min_graduation_year is not None
                and access_condition.min_graduation_year > current_year
            ):
                raise ValueError(
                    f"Graduation year {access_condition.min_graduation_year} cannot be in the future"
                )
            elif access_condition.min_graduation_year is None:
                raise ValueError("Graduation year cannot be None")

            # Query the database for an access condition by min_graduation_year
            db_access_condition = (
                db.query(AccessConditionModel)
                .filter(
                    AccessConditionModel.min_graduation_year
                    == access_condition.min_graduation_year
                )
                .filter(AccessConditionModel.created_by_id == current_user.id)
                .first()
            )

            # If access condition is found, raise a 404 error
            if db_access_condition:
                raise HTTPException(
                    status_code=404, detail="Access Condition Already Exist"
                )

        # If the condition is based on age, validate the age is provided
        elif access_condition.condition_type == ConditionType.age:
            if access_condition.max_age is None:
                raise ValueError("Age cannot be None")

            # Query the database for an access condition by max_age
            db_access_condition = (
                db.query(AccessConditionModel)
                .filter(AccessConditionModel.max_age == access_condition.max_age)
                .filter(AccessConditionModel.created_by_id == current_user.id)
                .first()
            )

            # If access condition is found, raise a 404 error
            if db_access_condition:
                raise HTTPException(
                    status_code=404, detail="Access Condition Already Exist"
                )

        # Create and save the access condition in the database
        db_access_condition = AccessConditionModel(
            condition_type=access_condition.condition_type,
            min_education_level_id=access_condition.min_education_level_id,
            min_mark=access_condition.min_mark,
            min_mention=access_condition.min_mention,
            min_graduation_year=access_condition.min_graduation_year,
            max_age=access_condition.max_age,
            created_by_id=current_user.id,
        )
        db.add(db_access_condition)
        db.commit()
        db.refresh(db_access_condition)

        # If the condition type is domain, associate the domains with the condition
        if access_condition.condition_type == ConditionType.domain:
            db_access_condition.domains = []
            db_access_condition.domains.extend(domains)
            db.commit()
        else:
            db_access_condition.domains = []
            db.commit()

        return db_access_condition
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback changes if any error occurs
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_access_conditions(
    db: Session, skip: int, limit: int, current_user: user_schemas.User = None
):
    try:
        # Retrieve access conditions from the database with pagination (offset and limit)
        query = db.query(AccessConditionModel).filter(
            AccessConditionModel.created_by_id == current_user.id
        )

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        access_conditions = query.all()
        return access_conditions
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback any changes in case of an error and raise an HTTPException
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_access_condition(db: Session, access_condition_id: int):
    try:
        # Query the database for an access condition by its ID
        db_access_condition = (
            db.query(AccessConditionModel)
            .filter(AccessConditionModel.id == access_condition_id)
            .first()
        )

        # If no access condition is found, raise a 404 error
        if db_access_condition is None:
            raise HTTPException(status_code=404, detail="Access Condition not found")

        return db_access_condition
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback any changes in case of an error and raise an HTTPException
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def update_access_condition(
    db: Session,
    access_condition_id: int,
    access_condition: access_condition_schemas.AccessConditionInput,
    current_user: user_schemas.User = None,
):
    try:
        # If the condition is based on education level, validate it exists in the database
        if access_condition.condition_type == ConditionType.education_level:
            education_level = (
                db.query(EducationLevelModel)
                .filter(
                    EducationLevelModel.id == access_condition.min_education_level_id
                )
                .first()
            )
            if not education_level:
                raise HTTPException(
                    status_code=404, detail="No valid Education Level found"
                )

            # Query the database for an access condition by min_education_level_id
            db_access_condition = (
                db.query(AccessConditionModel)
                .filter(
                    AccessConditionModel.id != access_condition_id,
                    AccessConditionModel.min_education_level_id
                    == access_condition.min_education_level_id,
                )
                .filter(AccessConditionModel.created_by_id == current_user.id)
                .first()
            )

            # If access condition is found, raise a 404 error
            if db_access_condition:
                raise HTTPException(
                    status_code=404, detail="Access Condition Already Exist"
                )

        # If the condition is based on domain, ensure domains are provided and valid
        elif access_condition.condition_type == ConditionType.domain:
            if access_condition.domain_ids is None:
                raise ValueError("Domains cannot be None")
            domains = (
                db.query(DomainModel)
                .filter(DomainModel.id.in_(access_condition.domain_ids))
                .all()
            )
            if not domains:
                raise HTTPException(status_code=404, detail="No valid Domain found")

            # Assuming domains is a list of DomainModel instances, you need their ids
            domain_ids = [domain.id for domain in domains]

            # Query the database for an access condition by domains
            subquery = (
                db.query(AccessConditionDomainModel.c.access_condition_id)
                .join(DomainModel)
                .filter(DomainModel.id.in_(domain_ids))
                .group_by(AccessConditionDomainModel.c.access_condition_id)
                .having(func.count(DomainModel.id) == len(domain_ids))
                .subquery()
            )

            db_access_condition = (
                db.query(AccessConditionModel)
                .filter(AccessConditionModel.id.in_(subquery))
                .filter(AccessConditionModel.id != access_condition_id,AccessConditionModel.created_by_id == current_user.id)
                .first()
            )

            # If access condition is found, raise a 404 error
            if db_access_condition:
                raise HTTPException(
                    status_code=404, detail="Access Condition Already Exist"
                )

        # If the condition is based on mention, validate the mention is provided
        elif access_condition.condition_type == ConditionType.mention:
            if access_condition.min_mention is None:
                raise ValueError("Mention cannot be None")

            # Query the database for an access condition by min_mention
            db_access_condition = (
                db.query(AccessConditionModel)
                .filter(
                    AccessConditionModel.id != access_condition_id,
                    AccessConditionModel.min_mention == access_condition.min_mention,
                )
                .filter(AccessConditionModel.created_by_id == current_user.id)
                .first()
            )

            # If access condition is found, raise a 404 error
            if db_access_condition:
                raise HTTPException(
                    status_code=404, detail="Access Condition Already Exist"
                )

        # If the condition is based on mark, validate the mark is provided
        elif access_condition.condition_type == ConditionType.mark:
            if access_condition.min_mark is None:
                raise ValueError("Mark cannot be None")

            # Query the database for an access condition by min_mark
            db_access_condition = (
                db.query(AccessConditionModel)
                .filter(
                    AccessConditionModel.id != access_condition_id,
                    AccessConditionModel.min_mark == access_condition.min_mark,
                )
                .filter(AccessConditionModel.created_by_id == current_user.id)
                .first()
            )

            # If access condition is found, raise a 404 error
            if db_access_condition:
                raise HTTPException(
                    status_code=404, detail="Access Condition Already Exist"
                )

        # If the condition is based on graduation year, validate it is not in the future
        elif access_condition.condition_type == ConditionType.graduation_year:
            current_year = datetime.now().year
            if (
                access_condition.min_graduation_year is not None
                and access_condition.min_graduation_year > current_year
            ):
                raise ValueError(
                    f"Graduation year {access_condition.min_graduation_year} cannot be in the future"
                )
            elif access_condition.min_graduation_year is None:
                raise ValueError("Graduation year cannot be None")

            # Query the database for an access condition by min_graduation_year
            db_access_condition = (
                db.query(AccessConditionModel)
                .filter(
                    AccessConditionModel.id != access_condition_id,
                    AccessConditionModel.min_graduation_year
                    == access_condition.min_graduation_year,
                )
                .filter(AccessConditionModel.created_by_id == current_user.id)
                .first()
            )

            # If access condition is found, raise a 404 error
            if db_access_condition:
                raise HTTPException(
                    status_code=404, detail="Access Condition Already Exist"
                )

        # If the condition is based on age, validate the age is provided
        elif access_condition.condition_type == ConditionType.age:
            if access_condition.max_age is None:
                raise ValueError("Age cannot be None")

            # Query the database for an access condition by max_age
            db_access_condition = (
                db.query(AccessConditionModel)
                .filter(
                    AccessConditionModel.id != access_condition_id,
                    AccessConditionModel.max_age == access_condition.max_age,
                )
                .filter(AccessConditionModel.created_by_id == current_user.id)
                .first()
            )

            # If access condition is found, raise a 404 error
            if db_access_condition:
                raise HTTPException(
                    status_code=404, detail="Access Condition Already Exist"
                )

        # Find the access condition in the database and update it
        db_access_condition = (
            db.query(AccessConditionModel)
            .filter(AccessConditionModel.id == access_condition_id)
            .first()
        )
        db_access_condition.condition_type = access_condition.condition_type
        db_access_condition.min_education_level_id = (
            access_condition.min_education_level_id
        )
        db_access_condition.min_mark = access_condition.min_mark
        db_access_condition.min_mention = access_condition.min_mention
        db_access_condition.min_graduation_year = access_condition.min_graduation_year
        db_access_condition.max_age = access_condition.max_age

        db.commit()
        db.refresh(db_access_condition)

        # Handle domain updates if the condition type is 'domain'
        if access_condition.condition_type == ConditionType.domain:
            db_access_condition.domains = []
            db_access_condition.domains.extend(domains)
            db.commit()
        else:
            db_access_condition.domains = []
            db.commit()

        return db_access_condition
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def delete_access_condition(
    db: Session, access_condition_id: int, current_user: user_schemas.User = None
):
    try:
        # Check if the access condition exists in the database
        if not db.query(AccessConditionModel).filter_by(id=access_condition_id).first():
            raise HTTPException(status_code=404, detail="Access Condition not found")

        # Check if the access condition is referenced in other records
        is_referenced = (
            db.query(FiliereSchoolSiteAccessConditionModel)
            .filter(
                FiliereSchoolSiteAccessConditionModel.c.access_condition_id
                == access_condition_id
            )
            .first()
        )

        # If referenced, prevent deletion and raise an error
        if is_referenced:
            raise HTTPException(
                status_code=400,
                detail="Access Condition is referenced in other records and cannot be deleted",
            )

        # Delete the access condition if it is not referenced
        access_condition = db.query(AccessConditionModel).filter_by(id=access_condition_id).first()
        db.delete(access_condition)
        db.commit()
        return True
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

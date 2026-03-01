from sqlalchemy.orm import Session
from app.models.v1.domain import Domain as DomainModel
from app.models.v1.filiere import Filiere as FiliereModel
from app.models.v1.access_condition_domain import access_condition_domains as AccessConditionDomainModel
from app.models.v1.student_education_level import StudentEducationLevel as StudentEducationLevelModel
from app.schemas.v1 import domain as domain_schemas
from typing import List, Optional
from fastapi import HTTPException
from app.utils.helpers import domain_name_exists

def create_domain(db: Session, domain: domain_schemas.DomainInput):
    try:
        # Check if the domain name already exists in the database
        if domain_name_exists(db, domain.name):
            raise HTTPException(status_code=400, detail="Domain already exists.")
        
        # Create a new DomainModel instance with the provided name
        db_domain = DomainModel(name=domain.name)
        
        # Add the new domain to the session
        db.add(db_domain)
        
        # Commit the changes to the database
        db.commit()
        
        # Refresh the instance to get the updated state from the database
        db.refresh(db_domain)
        
        # Return the newly created domain
        return db_domain
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback the transaction in case of an error
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def get_domains(db: Session,search:str, skip: int, limit: int):
    try:
        # Retrieve domains with pagination

        query = db.query(DomainModel)
        
        if search is not None:
            query = query.filter(
                (DomainModel.name.ilike(f"%{search}%"))
            )
        
        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        domains = query.all()
        return domains  # Return the list of domains
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise an error


def get_domain(db: Session, domain_id: int):
    try:
        # Retrieve the domain by its ID
        db_domain = db.query(DomainModel).filter(DomainModel.id == domain_id).first()
        
        # Raise an error if the domain is not found
        if db_domain is None:
            raise HTTPException(status_code=404, detail="Domain not found")
        
        return db_domain  # Return the found domain
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise an error


def update_domain(db: Session, domain_id: int, domain: domain_schemas.DomainInput):
    try:
        # Check if the domain exists
        if not db.query(DomainModel).filter(DomainModel.id == domain_id).first():
            raise HTTPException(status_code=404, detail="Domain not found")
        
        # Check if the new domain name already exists, excluding the current domain
        if domain_name_exists(db, domain.name, exclude_id=domain_id):
            raise HTTPException(status_code=400, detail="Domain already exists.")
        
        # Update the domain name
        db_domain = db.query(DomainModel).filter(DomainModel.id == domain_id).first()
        db_domain.name = domain.name
        db.commit()  # Commit changes to the database
        db.refresh(db_domain)  # Refresh the instance with updated data
        return db_domain  # Return the updated domain
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error
        raise HTTPException(status_code=400, detail=str(e))  # Raise an error


def delete_domain(db: Session, domain_id: int):
    try:
        # Check if the domain exists in the database
        if not db.query(DomainModel).filter_by(id=domain_id).first():
            raise HTTPException(status_code=404, detail="Domain not found")

        # Check if the domain is referenced in any other table
        is_referenced = (
            db.query(AccessConditionDomainModel).filter(AccessConditionDomainModel.c.domain_id == domain_id).first() or
            db.query(FiliereModel).filter(FiliereModel.domain_id == domain_id).first() or 
            db.query(StudentEducationLevelModel).filter(StudentEducationLevelModel.domain_id == domain_id).first()
        )

        # If the domain is referenced, prevent deletion and raise an error
        if is_referenced:
            raise HTTPException(status_code=400, detail="Domain is referenced in other records and cannot be deleted")

        # Retrieve the domain to be deleted
        domain = db.query(DomainModel).filter_by(id=domain_id).first()
        
        # Delete the domain from the database
        db.delete(domain)
        db.commit()  # Commit the changes to the database
        
        return True  # Return True to indicate successful deletion
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()  # Rollback on error to maintain database integrity
        raise HTTPException(status_code=400, detail=str(e))  # Raise an error with the exception message



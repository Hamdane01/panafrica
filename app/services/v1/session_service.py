from sqlalchemy.orm import Session
from app.models.v1.session import Session as SessionModel
from app.models.v1.filiere_school_site_session import FiliereSchoolSiteSession as FiliereSchoolSiteSessionModel
from app.models.v1.student_session import StudentSession as StudentSessionModel
from app.models.v1.fee import Fee as FeeModel
from app.models.v1.interview import Interview as InterviewModel
from app.schemas.v1 import session as session_schemas
from typing import List, Optional
from fastapi import HTTPException
from app.models.v1.setting import Setting as SettingModel
from app.utils.helpers import session_name_exists


# Function to create a session
def create_session(db: Session, session: session_schemas.SessionInput):
   
    try:
        # Check if session name already exists
        if session_name_exists(db, session.name):
            raise HTTPException(status_code=400, detail="Session already exists.")
        
        # Create a new session
        db_session = SessionModel(name=session.name)
        db.add(db_session)
        db.commit()
        db.refresh(db_session)
        return db_session
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Function to retrieve a paginated list of sessions
def get_sessions(db: Session, search:str, skip: int, limit: int):
   
    try:
        
        query = db.query(SessionModel)
        
        if search is not None:
            query = query.filter(
                (SessionModel.name.ilike(f"%{search}%"))
            )

        # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)
            
        sessions = query.order_by(SessionModel.name).all()
        return sessions
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Function to retrieve a specific session by ID
def get_session(db: Session, session_id: int):
    
    try:
        db_session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
        if db_session is None:
            raise HTTPException(status_code=404, detail="Session not found")
        return db_session
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Function to update a session
def update_session(db: Session, session_id: int, session: session_schemas.SessionInput):
   
    try:
        # Check if session exists
        if not db.query(SessionModel).filter(SessionModel.id == session_id).first():
            raise HTTPException(status_code=404, detail="Session not found")

        # Check if session name already exists, excluding the current session
        if session_name_exists(db, session.name, exclude_id=session_id):
            raise HTTPException(status_code=400, detail="Session already exists.")
        
        # Update the session
        db_session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
        db_session.name = session.name
        db.commit()
        db.refresh(db_session)
        return db_session
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Function to delete a session
def delete_session(db: Session, session_id: int):
    
    try:
        # Check if session exists
        if not db.query(SessionModel).filter_by(id=session_id).first():
            raise HTTPException(status_code=404, detail="Session not found")

        # Check if session is referenced in other tables
        is_referenced = (
            db.query(SettingModel).filter(SettingModel.session_id == session_id).first() or
            db.query(FiliereSchoolSiteSessionModel).filter(FiliereSchoolSiteSessionModel.session_id == session_id).first() or
            db.query(FeeModel).filter(FeeModel.session_id == session_id).first() or
            db.query(InterviewModel).filter(InterviewModel.session_id == session_id).first() or
            db.query(StudentSessionModel).filter(StudentSessionModel.session_id == session_id).first()
        )

        if is_referenced:
            raise HTTPException(status_code=400, detail="Session is referenced in other records and cannot be deleted")

        # Delete session
        session = db.query(SessionModel).filter_by(id=session_id).first()
        db.delete(session)
        db.commit()
        return True
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

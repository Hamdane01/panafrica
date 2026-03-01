from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.v1.action_history import ActionHistory as ActionHistoryModel
from app.models.v1.user import User as UserModel
from app.models.v1.student import Student as StudentModel
from app.schemas.v1 import action_history as action_history_schemas
from sqlalchemy import asc, desc
from app.schemas.v1 import user as user_schemas


def create_action_history(db: Session, action_history: action_history_schemas.ActionHistoryInput, current_user: user_schemas.User = None):
    try:
        pass
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback any changes in case of an error and raise an HTTPException
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
        


def get_actions_history(db: Session, skip: int, limit: int):
    try:
        # Retrieve actions history from the database with pagination (offset and limit)
        query = db.query(ActionHistoryModel)
    
       # Apply pagination only if `skip` and `limit` are provided
        if skip is not None:
            query = query.offset(skip)
        if limit is not None:
            query = query.limit(limit)

        actions_history = query.all()
        return actions_history
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback any changes in case of an error and raise an HTTPException
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


def search_actions_history(db: Session,search_action_history: action_history_schemas.SearchActionsHistoryInput, skip: int, limit: int):
    
    try:
       

        # Build the base query for searching student actions_history with joins to related models
        query = (
            db.query(ActionHistoryModel).outerjoin(UserModel).outerjoin(StudentModel)
            .filter(
                # Apply filters for various fields like action_history details, etc.
                (ActionHistoryModel.details.ilike(f"%{search_action_history.search}%"))
            )
        )

        if search_action_history.user_id:
            query = query.filter(ActionHistoryModel.user_id == search_action_history.user_id)

            
        if search_action_history.student_id:
            query = query.filter(ActionHistoryModel.student_id == search_action_history.student_id)


        if search_action_history.action_type:
            query = query.filter(ActionHistoryModel.action_type == search_action_history.action_type)

            
        if search_action_history.entity:
            query = query.filter(ActionHistoryModel.entity == search_action_history.entity)

        if search_action_history.entity_id:
            query = query.filter(ActionHistoryModel.entity_id == search_action_history.entity_id)

            
        if search_action_history.creation_date:
            query = query.filter(ActionHistoryModel.created_at == search_action_history.creation_date)

        # Sorting logic based on the column specified
        
        if search_action_history.sort_by == "user":
            column = getattr(UserModel, "first_name", None)
        elif search_action_history.sort_by == "student":
            column = getattr(StudentModel, "first_name", None)
        elif search_action_history.sort_by == "action_type":
            column = getattr(ActionHistoryModel, "action_type", None)
        elif search_action_history.sort_by == "entity":
            column = getattr(ActionHistoryModel, "entity", None)
       

        # Apply sorting direction
        if search_action_history.order == 'asc':
            query = query.order_by(asc(column))
        elif search_action_history.order == 'desc':
            query = query.order_by(desc(column))

        # Execute the query with pagination
        actions_history = query.all()

        return actions_history
    except HTTPException as e:
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    

def get_action_history(db: Session, action_history_id: int):
    try:
        # Query the database for an action history by its ID
        db_action_history = db.query(ActionHistoryModel).filter(ActionHistoryModel.id == action_history_id).first()

        # If no action history is found, raise a 404 error
        if db_action_history is None:
            raise HTTPException(status_code=404, detail="Access Condition not found")

        return db_action_history
    except HTTPException as e:
        raise e
    except Exception as e:
        # Rollback any changes in case of an error and raise an HTTPException
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))




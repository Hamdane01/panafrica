from typing import List
from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from app.models.v1.permissions_groupe import PermissionsGroup
from app.models.v1.permission import Permission
from app.models.v1.permissions_category import PermissionsCategory, PermissionsCategoryEnum

class PermissionsCategoryService:
    """
    Service for managing permission categories in the system.
    
    This service provides methods to interact with permission categories, including
    retrieving, creating, updating, and deleting permission categories.
    """
    
    @staticmethod
    def get_all(db: Session) -> List[PermissionsCategory]:
        """
        Retrieves all permissions categories from the database.
        
        Args:
            db (Session): The database session.
            
        Returns:
            List[PermissionsCategory]: A list of all permission categories.
            
        Raises:
            HTTPException: If there's an error retrieving the permission categories:
                - 400: Invalid input parameter.
                - 500: Database error or unexpected error.
        """
        try:
            permissionsCategories = db.query(PermissionsCategory).all()
            return permissionsCategories
        except SQLAlchemyError as e:
            raise HTTPException(status_code=500, detail=f"Database error while retrieving permissions categories")
        except ValueError as e:
            raise HTTPException(status_code=400, detail=f"Invalid input parameter")
        except HTTPException as e:
            raise e
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Unexpected error retrieving permissions categories")
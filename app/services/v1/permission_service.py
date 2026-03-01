from typing import List, Dict
from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from app.models.v1.permissions_groupe import PermissionsGroup
from app.models.v1.permission import Permission as PermissionModel
from app.models.v1.role import Role as RoleModel
from app.schemas.v1.permission import PermissionsCategoryEnum
from app.models.v1.permissions_category import PermissionsCategoryEnum
from app.models.v1.user import User as UserModel
from app.models.v1.user_role import user_roles
from app.models.v1.role_permission import role_permissions
import logging

# Create a logger instance
logger = logging.getLogger(__name__)


class PermissionService:
    @staticmethod
    def get_permission_by_category(db: Session, category_id: str) -> List[Dict]:
        """
        Retrieves all permission groups (with their nested permissions)
        for a given permission category.

        The returned structure is a list of dictionaries, each representing
        a permission group with the following format:

        {
            "id": "<group_id>",
            "name": "<group_name>",
            "description": "<group_description>",
            "created_at": "<group_created_at>",
            "Permissions": [
                {
                    "id": "<permission_id>",
                    "name": "<permission_name>",
                    "description": "<permission_description>",
                    "category_permission_id": "<category_id>",
                    "permissions_groupes_id": "<group_id>",
                    "created_at": "<permission_created_at>"
                },
                ...
            ]
        }

        Only permissions belonging to the specified category (i.e., where 
        Permission.category_permission_id == category_id) are included.
        """
        try:
            category_ids = (
                [PermissionsCategoryEnum.SCHOOL_ADMIN] if category_id == PermissionsCategoryEnum.SCHOOL_ADMIN
                else [PermissionsCategoryEnum.SCHOLARSHIP_ORGANIZATION] if category_id == PermissionsCategoryEnum.SCHOLARSHIP_ORGANIZATION
                else [PermissionsCategoryEnum.MINISTRY] if category_id == PermissionsCategoryEnum.MINISTRY
                else [PermissionsCategoryEnum.EMBASSY] if category_id == PermissionsCategoryEnum.EMBASSY
                else [PermissionsCategoryEnum.TLS_ADMIN, PermissionsCategoryEnum.TLS_AGENT]
            )
            groups = (
                db.query(PermissionsGroup)
                .join(PermissionsGroup.permissions)
                .filter(PermissionModel.category_permission_id.in_(category_ids))
                .all()
            )

            output = []
            for group in groups:
                perms = [
                    {
                        "id": perm.id,
                        "name": perm.name,
                        "description": perm.description,
                        "category_permission_id": perm.category_permission_id,
                        "permissions_groupes_id": perm.permissions_groupes_id,
                        "created_at": perm.created_at.isoformat() if perm.created_at else None,
                    }
                    for perm in group.permissions
                    if perm.category_permission_id in category_ids
                ]
                group_data = {
                    "id": group.id,
                    "name": group.name,
                    "description": group.description,
                    "created_at": group.created_at.isoformat() if group.created_at else None,
                    "permissions": perms,
                }
                output.append(group_data)

            return output
        except SQLAlchemyError as e:
            raise HTTPException(status_code=500, detail=f"Database error while retrieving permissions")
        except ValueError as e:
            raise HTTPException(status_code=400, detail=f"Invalid input parameter: {str(e)}")
        except HTTPException as e:
            raise e
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Unexpected error retrieving permissions")

    @staticmethod
    def get_all_permission_by_groupe(db: Session) -> List[Dict]:
        """
        Retrieves all permission groups along with their nested permissions.

        The returned structure is a list of dictionaries, each representing
        a permission group with the following format:

        {
            "id": "<group_id>",
            "name": "<group_name>",
            "description": "<group_description>",
            "created_at": "<group_created_at>",
            "Permissions": [
                {
                    "id": "<permission_id>",
                    "name": "<permission_name>",
                    "description": "<permission_description>",
                    "category_permission_id": "<category_id>",
                    "permissions_groupes_id": "<group_id>",
                    "created_at": "<permission_created_at>"
                },
                ...
            ]
        }
        """
        try:
            groups = db.query(PermissionsGroup).all()
            output = []
            for group in groups:
                perms = [
                    {
                        "id": perm.id,
                        "name": perm.name,
                        "description": perm.description,
                        "category_permission_id": perm.category_permission_id,
                        "permissions_groupes_id": perm.permissions_groupes_id,
                        "created_at": perm.created_at.isoformat() if perm.created_at else None,
                    }
                    for perm in group.permissions
                ]
                group_data = {
                    "id": group.id,
                    "name": group.name,
                    "description": group.description,
                    "created_at": group.created_at.isoformat() if group.created_at else None,
                    "Permissions": perms,
                }
                output.append(group_data)
            return output
        except SQLAlchemyError as e:
            raise HTTPException(status_code=500, detail=f"Database error while retrieving permissions")
        except HTTPException as e:
            raise e
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Unexpected error retrieving permissions")
        
    @staticmethod
    def has_permission(db: Session, user_id: int, permission_ids: list, _or: bool) -> bool:
        """
        Checks if a user has any of the specified permissions.

        Args:
            db: Database session.
            user: User instance.
            permission_ids: List of permission IDs to check.
            _or: If True, the user must have at least one of the permissions (OR logic). 
                 If False, the user must have all the permissions (AND logic).

        Returns:
            bool: True if the user has the required permissions, False otherwise.
        """
        # Convert the list of permission_ids into a set for efficiency
        permission_ids_set = set(permission_ids)
        
        
        logger.error(f"_or: {_or}")
        if _or:
            # OR logic: Check if the user has at least one of the permissions
            result = db.query(PermissionModel.id).join(RoleModel.permissions).join(user_roles).filter(
                user_roles.c.user_id == user_id,  # Filter by the user's roles
                PermissionModel.id.in_(permission_ids_set)  # Check if the user has any of the permissions
            ).first()
           
            return result
        else:
            # AND logic: Check if the user has all the permissions
            result = db.query(PermissionModel.id).join(RoleModel.permissions).join(user_roles).filter(
                user_roles.c.user_id == user_id,  # Filter by the user's roles
                PermissionModel.id.in_(permission_ids_set)  # Check if the user has all of the permissions
            ).all()
            return len(result) == len(permission_ids_set)  # Check if all permissions are matched

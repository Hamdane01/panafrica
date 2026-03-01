# --- START OF FILE role_service.py ---

from typing import Optional, List, Set
from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException, status
from sqlalchemy import select, update, insert, delete
from app.models.v1.role import Role as RoleModel
from app.models.v1.user import User as UserModel
from app.models.v1.permission import Permission as PermissionModel
# from app.models.v1.role_permission import role_permissions as RolePermissionAssociation # If needed for direct manipulation
from app.models.v1.user_role import user_roles as user_roles_association # Association table for users and roles
from app.schemas.v1 import role as role_schemas
from app.schemas.v1.permission import PermissionsCategoryEnum
import logging # Optional: for logging errors

# Configure logging (optional)
# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

# Define category groups as a constant for better readability and maintainability
CATEGORY_GROUPS = {
    PermissionsCategoryEnum.TLS_ADMIN: "TLS",
    PermissionsCategoryEnum.TLS_AGENT: "TLS",
    PermissionsCategoryEnum.SCHOOL_ADMIN: "SCHOOL"
}

class RoleService:
    """
    Service class for handling role-related operations.

    Provides methods for CRUD operations on roles, managing permissions,
    and associating roles with users.
    """

    @staticmethod
    def _validate_permissions_category(role_category_id: PermissionsCategoryEnum, permissions: List[PermissionModel]):
        """
        Helper function to validate permission categories against a role's category.

        Parameters:
            role_category_id (PermissionsCategoryEnum): The category ID of the role.
            permissions (List[PermissionModel]): List of permissions to validate.

        Raises:
            HTTPException: If the role category is invalid or if any permission's
                           category does not match the role's category group.
        """
        role_group = CATEGORY_GROUPS.get(role_category_id)
        if not role_group:
            # logger.error(f"Invalid role category provided: {role_category_id}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid role category specified: {role_category_id}"
            )

        mismatched_permissions = []
        for perm in permissions:
            perm_group = CATEGORY_GROUPS.get(perm.category_permission_id)
            if perm_group != role_group:
                mismatched_permissions.append(perm.id)

        if mismatched_permissions:
            # logger.error(f"Permissions {mismatched_permissions} do not belong to role category group {role_group}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(f"One or more permissions ({', '.join(map(str, mismatched_permissions))}) "
                        f"do not belong to the role's category group '{role_group}'")
            )

    @staticmethod
    def search(
        db: Session,
        skip: int = 0,
        limit: int = 5,
        search: Optional[str] = None,
        sort_by: str = "created_at",
        sort_desc: bool = True,
        active: Optional[bool] = None,
        is_default: Optional[bool] = None,
    ) -> List[RoleModel]:
        """
        Retrieve roles with filtering, search, sorting, and pagination.
        """
        try:
            query = db.query(RoleModel)

            if search:
                search_term = f"%{search}%"
                query = query.filter(
                    RoleModel.name.ilike(search_term) | RoleModel.description.ilike(search_term)
                )

            if active is not None:
                query = query.filter(RoleModel.active == active)

            if is_default is not None:
                query = query.filter(RoleModel.is_default == is_default)

            sort_column = getattr(RoleModel, sort_by, None)
            if sort_column:
                query = query.order_by(sort_column.desc() if sort_desc else sort_column)
            else:
                 query = query.order_by(RoleModel.created_at.desc() if sort_desc else RoleModel.created_at) # Default sort

            # Eager load permissions to avoid N+1 queries if needed frequently after search
            # query = query.options(joinedload(RoleModel.permissions))

            roles = query.offset(skip).limit(limit).all()
            return roles
        except HTTPException as e:
            raise e
        except Exception as e:
            # logger.error(f"Error searching roles: {e}", exc_info=True)
            # No rollback needed for read operation
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"An error occurred while searching for roles."
            )

    @staticmethod
    def create_role(db: Session, role_data: role_schemas.RoleInput) -> RoleModel:
        """
        Create a new role with specified permissions.
        """
        try:
            # Check if role name already exists (optional, depends on requirements)
            existing_role = db.query(RoleModel).filter(RoleModel.name == role_data.name).first()
            if existing_role:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Role with name already exists.")


            db_role = RoleModel(
                name=role_data.name,
                description=role_data.description,
                category_permission_id=role_data.category_permission_id,
                is_default=False,
                active=True
            )
            db.add(db_role)
            db.flush()

            # Fetch and validate permissions
            permissions = []
            if role_data.permissions_array:
                permissions = db.query(PermissionModel).filter(
                    PermissionModel.id.in_(role_data.permissions_array)
                ).all()

                # Verify all requested permissions were found
                found_permission_ids = {p.id for p in permissions}
                missing_permission_ids = set(role_data.permissions_array) - found_permission_ids
                if missing_permission_ids:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Permissions not found: {', '.join(map(str, missing_permission_ids))}"
                    )

                # Validate categories
                RoleService._validate_permissions_category(db_role.category_permission_id, permissions)

            # Assign permissions relationship
            db_role.permissions = permissions

            db.commit()
            db.refresh(db_role) # Refresh to load relationships properly
            # logger.info(f"Role '{db_role.name}' (ID: {db_role.id}) created successfully.")
            return db_role

        except HTTPException as http_exc:
            db.rollback()
            raise http_exc # Re-raise validation or conflict errors
        except Exception as e:
            db.rollback()
            # logger.error(f"Error creating role '{role_data.name}': {e}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"An unexpected error occurred while creating the role."
            )

    @staticmethod
    def update_role(db: Session, role_id: int, role_data: role_schemas.RoleInput) -> RoleModel:
        """
        Update an existing role's details and permissions.
        """
        db_role = db.query(RoleModel).get(role_id)
        if not db_role:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")

        try:
            # Check for name conflict if name is being changed
            if role_data.name != db_role.name:
                existing_role = db.query(RoleModel).filter(RoleModel.name == role_data.name, RoleModel.id != role_id).first()
                if existing_role:
                    raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Role with name '{role_data.name}' already exists.")

            # Update basic fields
            db_role.name = role_data.name
            db_role.description = role_data.description
            db_role.category_permission_id = role_data.category_permission_id
            # Note: is_default and active are typically managed by specific methods (set_default_role, activate/deactivate)

            # Fetch and validate permissions
            permissions = []
            if role_data.permissions_array:
                permissions = db.query(PermissionModel).filter(
                    PermissionModel.id.in_(role_data.permissions_array)
                ).all()

                # Verify all requested permissions were found
                found_permission_ids = {p.id for p in permissions}
                missing_permission_ids = set(role_data.permissions_array) - found_permission_ids
                if missing_permission_ids:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Permissions not found: {', '.join(map(str, missing_permission_ids))}"
                    )

                # Validate categories after potential role category change
                RoleService._validate_permissions_category(db_role.category_permission_id, permissions)

            # Update permissions relationship (replaces existing)
            db_role.permissions = permissions

            db.commit()
            db.refresh(db_role)
            # logger.info(f"Role ID: {role_id} updated successfully.")
            return db_role

        except HTTPException as http_exc:
            db.rollback()
            raise http_exc
        except Exception as e:
            db.rollback()
            # logger.error(f"Error updating role ID {role_id}: {e}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"An unexpected error occurred while updating the role."
            )

    @staticmethod
    def get_roles(db: Session, skip: int = 0, limit: int = 10) -> List[RoleModel]:
        """Retrieve roles with pagination."""
        try:
            return db.query(RoleModel).offset(skip).limit(limit).all()
        except HTTPException as e:
            raise e
        except Exception as e:
            # logger.error(f"Error retrieving roles with pagination: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to retrieve roles.")

    @staticmethod
    def get_all_roles(db: Session) -> List[RoleModel]:
        """Retrieve all roles."""
        try:
            return db.query(RoleModel).all()
        except HTTPException as e:
            raise e
        except Exception as e:
            # logger.error(f"Error retrieving all roles: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to retrieve all roles.")

    @staticmethod
    def get_all_by_category_permission_id(db: Session, category_permission_id: PermissionsCategoryEnum) -> List[RoleModel]:
        """Retrieve all roles filtered by category_permission_id."""
        try:
            return db.query(RoleModel).filter(RoleModel.category_permission_id == category_permission_id).all()
        except HTTPException as e:
            raise e
        except Exception as e:
            # logger.error(f"Error retrieving roles by category {category_permission_id}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve roles for category {category_permission_id}.")

    @staticmethod
    def get_roles_by_category_permission_id(
        db: Session,
        category_permission_id: PermissionsCategoryEnum,
        skip: int = 0,
        limit: int = 10
    ) -> List[RoleModel]:
        """Retrieve roles by category_permission_id with pagination."""
        try:
            return db.query(RoleModel)\
                     .filter(RoleModel.category_permission_id == category_permission_id)\
                     .offset(skip)\
                     .limit(limit)\
                     .all()
        except HTTPException as e:
            raise e
        except Exception as e:
            # logger.error(f"Error retrieving roles by category {category_permission_id} with pagination: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to retrieve paginated roles for category {category_permission_id}.")

    @staticmethod
    def get_role(db: Session, role_id: int) -> RoleModel:
        """Retrieve a specific role by its ID, optionally eager loading permissions."""
        try:
            # Using options(joinedload(...)) is efficient if you always need permissions
            db_role = db.query(RoleModel).options(joinedload(RoleModel.permissions)).get(role_id)
            # Alternative: db_role = db.query(RoleModel).get(role_id) # Lazy loading
            if db_role is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
            return db_role
        except HTTPException as http_exc:
            raise http_exc
        except Exception as e:
            # logger.error(f"Error retrieving role ID {role_id}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to retrieve role details.")

    @staticmethod
    def get_active_roles(db: Session, skip: int = 0, limit: int = 10) -> List[RoleModel]:
        """Retrieve active roles with pagination."""
        try:
            return db.query(RoleModel).filter(RoleModel.active == True).offset(skip).limit(limit).all()
        except HTTPException as e:
            raise e
        except Exception as e:
            # logger.error(f"Error retrieving active roles: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to retrieve active roles.")

    @staticmethod
    def get_deactivated_roles(db: Session, skip: int = 0, limit: int = 10) -> List[RoleModel]:
        """Retrieve inactive roles with pagination."""
        try:
            return db.query(RoleModel).filter(RoleModel.active == False).offset(skip).limit(limit).all()
        except HTTPException as e:
            raise e
        except Exception as e:
            # logger.error(f"Error retrieving disabled roles: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to retrieve disabled roles.")

    @staticmethod
    def delete_role(db: Session, role_id: int) -> bool:
        """Delete a role by its ID if it's not default and not in use."""
        db_role = db.query(RoleModel).get(role_id)
        if not db_role:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")

        if db_role.is_default:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot delete the default role. Set another role as default first.")

        try:
            # Check if any users are assigned this role
            user_count = db.query(user_roles_association).filter(user_roles_association.c.role_id == role_id).count()
            if user_count > 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Role cannot be deleted because it is assigned to user(s). Please migrate users first."
                )

            # Permissions are handled by relationship cascade or manual removal if needed.
            # If cascade='delete, delete-orphan' is set on Role.permissions, they will be handled.
            # Otherwise, associations in role_permissions might need manual clearing if the table exists and is managed separately.
            # db.execute(delete(RolePermissionAssociation).where(RolePermissionAssociation.c.role_id == role_id)) # If needed

            db.delete(db_role)
            db.commit()
            # logger.info(f"Role ID: {role_id} deleted successfully.")
            return True

        except HTTPException as http_exc:
            db.rollback()
            raise http_exc
        except Exception as e:
            db.rollback()
            # logger.error(f"Error deleting role ID {role_id}: {e}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An unexpected error occurred while deleting the role."
            )

    @staticmethod
    def activate_role(db: Session, role_id: int) -> RoleModel:
        """Activate an existing role."""
        db_role = db.query(RoleModel).get(role_id)
        if not db_role:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")

        if db_role.active:
             # Optionally, just return the role if already active, or raise 400
             # raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Role is already active.")
             return db_role

        try:
            db_role.active = True
            db.commit()
            db.refresh(db_role)
            # logger.info(f"Role ID: {role_id} activated successfully.")
            return db_role
        except HTTPException as e:
            raise e
        except Exception as e:
            db.rollback()
            # logger.error(f"Error activating role ID {role_id}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to activate role.")

    @staticmethod
    def deactivate_role(db: Session, role_id: int) -> RoleModel:
        """Deactivate an existing role, unless it's the default role."""
        db_role = db.query(RoleModel).get(role_id)
        if not db_role:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")

        if not db_role.active:
            # Optionally, just return the role if already inactive, or raise 400
            # raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Role is already inactive.")
             return db_role

        if db_role.is_default:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Default roles cannot be deactivated.")

        try:
            db_role.active = False
            db.commit()
            db.refresh(db_role)
            # logger.info(f"Role ID: {role_id} deactivated successfully.")
            return db_role
        except HTTPException as e:
            raise e
        except Exception as e:
            db.rollback()
            # logger.error(f"Error deactivating role ID {role_id}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to deactivate role.")

    @staticmethod
    def set_default_role(db: Session, role_id: int) -> RoleModel:
        """Set a role as default for its category, unsetting others in the same category."""
        role_to_set = db.query(RoleModel).get(role_id)
        if not role_to_set:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")

        if not role_to_set.active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot set an inactive role as default.")

        if role_to_set.is_default:
             # Optionally, just return the role if already default, or raise 400
             # raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Role is already the default for its category.")
            return role_to_set

        try:
            # Unset other default roles in the same category
            db.query(RoleModel).filter(
                RoleModel.category_permission_id == role_to_set.category_permission_id,
                RoleModel.id != role_id, # Don't unset the one we are about to set
                RoleModel.is_default == True
            ).update({RoleModel.is_default: False}, synchronize_session=False) # synchronize_session=False is often safer with bulk updates

            # Set the target role as default
            role_to_set.is_default = True
            db.commit()
            db.refresh(role_to_set)
            # logger.info(f"Role ID: {role_id} set as default for category {role_to_set.category_permission_id}.")
            return role_to_set
        except HTTPException as e:
            raise e
        except Exception as e:
            db.rollback()
            # logger.error(f"Error setting role ID {role_id} as default: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to set default role.")

    @staticmethod
    def update_role_permissions(db: Session, role_id: int, permissions_input: role_schemas.RolePermissionsIdsInput) -> RoleModel:
        """Update only the permissions associated with a role."""
        db_role = db.query(RoleModel).get(role_id)
        if not db_role:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")

        try:
            permissions = []
            if permissions_input.permissions:
                permissions = db.query(PermissionModel).filter(
                    PermissionModel.id.in_(permissions_input.permissions)
                ).all()

                # Verify all requested permissions were found
                found_permission_ids = {p.id for p in permissions}
                missing_permission_ids = set(permissions_input.permissions) - found_permission_ids
                if missing_permission_ids:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Permissions not found: {', '.join(map(str, missing_permission_ids))}"
                    )

                # Validate categories
                RoleService._validate_permissions_category(db_role.category_permission_id, permissions)

            # Update permissions relationship (replaces existing)
            db_role.permissions = permissions

            db.commit()
            db.refresh(db_role)
            # logger.info(f"Permissions updated for role ID: {role_id}.")
            return db_role

        except HTTPException as http_exc:
            db.rollback()
            raise http_exc
        except Exception as e:
            db.rollback()
            # logger.error(f"Error updating permissions for role ID {role_id}: {e}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An unexpected error occurred while updating role permissions."
            )

    @staticmethod
    def get_all_users_by_role_id(db: Session, role_id: int) -> List[UserModel]:
        """Retrieve all users associated with a specific role."""
        # Check if role exists first for better error message
        role_exists = db.query(RoleModel.id).filter_by(id=role_id).first()
        if not role_exists:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
        try:
            users = db.query(UserModel)\
                      .join(user_roles_association)\
                      .filter(user_roles_association.c.role_id == role_id)\
                      .all()
            return users
        except HTTPException as e:
            raise e
        except Exception as e:
            # logger.error(f"Error retrieving all users for role ID {role_id}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to retrieve users for the role.")

    @staticmethod
    def get_users_by_role_id(db: Session, role_id: int, skip: int = 0, limit: int = 10) -> List[UserModel]:
        """Retrieve users associated with a specific role with pagination."""
        role_exists = db.query(RoleModel.id).filter_by(id=role_id).first()
        if not role_exists:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
        try:
            users = db.query(UserModel)\
                      .join(user_roles_association)\
                      .filter(user_roles_association.c.role_id == role_id)\
                      .offset(skip)\
                      .limit(limit)\
                      .all()
            return users
        except HTTPException as e:
            raise e
        except Exception as e:
            # logger.error(f"Error retrieving paginated users for role ID {role_id}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to retrieve paginated users for the role.")

    @staticmethod
    def migrate_users(db: Session, old_role_id: int, new_role_id: int) -> List[UserModel]:
        """
        Migrate users from an old role to a new role.

        Assigns the new role if the user doesn't have it, and always removes the old role.
        """
        if old_role_id == new_role_id:
             raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Old role and new role cannot be the same.")

        old_role = db.query(RoleModel).get(old_role_id)
        if not old_role:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Old role not found")

        new_role = db.query(RoleModel).get(new_role_id)
        if not new_role:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="New role not found")

        # Ensure roles are compatible (e.g., same category group) - optional check
        old_group = CATEGORY_GROUPS.get(old_role.category_permission_id)
        new_group = CATEGORY_GROUPS.get(new_role.category_permission_id)
        if old_group != new_group:
             raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Cannot migrate users between different category groups ('{old_group}' to '{new_group}').")

        try:
            # Eager load roles for efficiency
            users_to_migrate = db.query(UserModel)\
                                 .options(joinedload(UserModel.roles))\
                                 .join(user_roles_association)\
                                 .filter(user_roles_association.c.role_id == old_role_id)\
                                 .all()

            updated_users = []
            for user in users_to_migrate:
                current_role_ids = {r.id for r in user.roles}

                needs_update = False
                # Remove old role if present
                if old_role_id in current_role_ids:
                    user.roles.remove(old_role)
                    needs_update = True

                # Add new role if not present
                if new_role_id not in current_role_ids:
                    user.roles.append(new_role)
                    needs_update = True # Should be true if old role was removed, but check again

                if needs_update:
                    updated_users.append(user)
                    db.add(user) # Mark user for update

            if updated_users:
                db.commit()
                # logger.info(f"Migrated {len(updated_users)} users from role {old_role_id} to role {new_role_id}.")
            # else:
                # logger.info(f"No users needed migration from role {old_role_id} to role {new_role_id}.")

            # Refresh might be needed if you return detailed user info including updated roles immediately
            # for user in updated_users:
            #     db.refresh(user)

            return updated_users # Return the list of users whose roles were modified

        except HTTPException as http_exc:
            db.rollback()
            raise http_exc
        except Exception as e:
            db.rollback()
            # logger.error(f"Error migrating users from role {old_role_id} to {new_role_id}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="An error occurred during user migration.")

    @staticmethod
    def assign_role_to_user(db: Session, user_id: int, role_id: int) -> UserModel:
        """Assign a specific role to a single user."""
        user = db.query(UserModel).options(joinedload(UserModel.roles)).get(user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        role = db.query(RoleModel).get(role_id)
        if not role:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")

        try:
            # Check if user already has the role
            if role in user.roles:
                # Optionally raise an error or just return the user
                # raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User already has this role.")
                return user

            user.roles.append(role)
            db.commit()
            db.refresh(user) # Refresh to show the added role
            # logger.info(f"Assigned role ID {role_id} to user ID {user_id}.")
            return user
        except HTTPException as e:
            raise e
        except Exception as e:
            db.rollback()
            # logger.error(f"Failed to assign role {role_id} to user {user_id}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to assign role to user.")

    @staticmethod
    def unassign_role_from_user(db: Session, user_id: int, role_id: int) -> UserModel:
        """Unassign a specific role from a single user."""
        user = db.query(UserModel).options(joinedload(UserModel.roles)).get(user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        role = db.query(RoleModel).get(role_id)
        if not role:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found") # Or role might just not be assigned

        try:
             # Check if user actually has the role
            if role not in user.roles:
                 # Optionally raise an error or just return the user
                 # raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User does not have this role.")
                 return user

            user.roles.remove(role)
            db.commit()
            db.refresh(user) # Refresh to show the removed role
            # logger.info(f"Unassigned role ID {role_id} from user ID {user_id}.")
            return user
        except HTTPException as e:
            raise e
        except Exception as e:
            db.rollback()
            # logger.error(f"Failed to unassign role {role_id} from user {user_id}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to unassign role from user.")

    @staticmethod
    def assign_role_to_users(db: Session, role_id: int, user_ids: List[int]) -> List[UserModel]:
        """Assign a specific role to multiple users."""
        if not user_ids:
            return []

        role = db.query(RoleModel).get(role_id)
        if not role:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")

        try:
            # Fetch users and eager load roles to check existing assignments efficiently
            users = db.query(UserModel).options(joinedload(UserModel.roles)).filter(UserModel.id.in_(user_ids)).all()

            found_user_ids = {u.id for u in users}
            missing_user_ids = set(user_ids) - found_user_ids
            if missing_user_ids:
                 raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Users not found: {', '.join(map(str, missing_user_ids))}")

            updated_users = []
            for user in users:
                if role not in user.roles:
                    user.roles.append(role)
                    db.add(user) # Mark for update
                    updated_users.append(user)

            if updated_users:
                db.commit()
                # logger.info(f"Assigned role ID {role_id} to {len(updated_users)} users.")
                # Refresh might be needed if returning detailed info
                # for user in updated_users: db.refresh(user)
            # else:
                # logger.info(f"Role ID {role_id} was already assigned to all specified users.")

            return users # Return all users queried, even if not updated

        except HTTPException as http_exc:
            db.rollback()
            raise http_exc
        except Exception as e:
            db.rollback()
            # logger.error(f"Failed to assign role {role_id} to users {user_ids}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to assign role to users.")

    @staticmethod
    def unassign_role_from_users(db: Session, role_id: int, user_ids: List[int]) -> List[UserModel]:
        """Unassign a specific role from multiple users."""
        if not user_ids:
            return []

        role = db.query(RoleModel).get(role_id)
        if not role:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")

        try:
             # Fetch users and eager load roles to check existing assignments efficiently
            users = db.query(UserModel).options(joinedload(UserModel.roles)).filter(UserModel.id.in_(user_ids)).all()

            found_user_ids = {u.id for u in users}
            missing_user_ids = set(user_ids) - found_user_ids
            if missing_user_ids:
                 raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Users not found: {', '.join(map(str, missing_user_ids))}")

            updated_users = []
            for user in users:
                if role in user.roles:
                    user.roles.remove(role)
                    db.add(user) # Mark for update
                    updated_users.append(user)

            if updated_users:
                db.commit()
                # logger.info(f"Unassigned role ID {role_id} from {len(updated_users)} users.")
                # Refresh might be needed if returning detailed info
                # for user in updated_users: db.refresh(user)
            # else:
                # logger.info(f"Role ID {role_id} was not assigned to any of the specified users.")

            return users # Return all users queried, even if not updated

        except HTTPException as http_exc:
            db.rollback()
            raise http_exc
        except Exception as e:
            db.rollback()
            # logger.error(f"Failed to unassign role {role_id} from users {user_ids}: {e}", exc_info=True)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to unassign role from users.")

# --- END OF FILE role_service.py ---


# from typing import Optional, List
# from sqlalchemy.orm import Session
# from fastapi import HTTPException, status
# from sqlalchemy import select, update, insert
# from app.models.v1.role import Role as RoleModel
# from app.models.v1.user import User as UserModel
# from app.models.v1.permission import Permission as PermissionModel
# from app.models.v1.role_permission import role_permissions as RolePermission  # Association table model, if needed
# from app.models.v1.user_role import user_roles  # Association table for users and roles
# from app.schemas.v1 import role as role_schemas
# from app.schemas.v1.permission import PermissionsCategoryEnum
# # Note: The old user_permission related schemas have been removed in the new structure.
# # Also, update_user_permissions is no longer applicable since the user_permission table is removed.

# class RoleService:
#     """
#     Service class for handling role-related operations.
    
#     This class provides methods for creating, retrieving, updating, and deleting roles,
#     as well as managing role permissions and retrieving users associated with roles.
#     """
#     @staticmethod
#     def search(
#         db: Session,
#         skip: int = 0,
#         limit: int = 5,
#         search: Optional[str] = None,
#         sort_by: str = "created_at",
#         sort_desc: bool = True,
#         active: Optional[bool] = None,
#         is_default: Optional[bool] = None,
#     ) -> List[RoleModel]:
#         """
#         Retrieve all roles with optional filtering, search, and sorting.

#         Parameters:
#             db (Session): The database session.
#             skip (int): Number of records to skip.
#             limit (int): Maximum number of records to retrieve.
#             search (Optional[str]): Search term to filter roles by name or description.
#             sort_by (str): Field to sort by (default: 'created_at').
#             sort_desc (bool): If True, sort in descending order; otherwise, ascending.
#             active (Optional[bool]): Filter by active status (True, False, or None for no filter).
#             is_default (Optional[bool]): Filter by default status (True, False, or None for no filter).

#         Returns:
#             List[RoleModel]: A list of RoleModel instances that match the filtering and sorting criteria.
            
#         Raises:
#             HTTPException: If there's an error during the search operation.
#         """
#         try:
#             # Initialize the query for RoleModel
#             query = db.query(RoleModel)
            
#             # Apply search filter if provided
#             if search:
#                 query = query.filter(
#                     RoleModel.name.ilike(f"%{search}%") | RoleModel.description.ilike(f"%{search}%")
#                 )
            
#             # Apply filter on active if specified
#             if active is not None:
#                 query = query.filter(RoleModel.active == active)
            
#             # Apply filter on is_default if specified
#             if is_default is not None:
#                 query = query.filter(RoleModel.is_default == is_default)
            
#             # Apply sorting based on the specified column and direction
#             sort_column = getattr(RoleModel, sort_by, None)
#             if sort_column is not None:
#                 if sort_desc:
#                     query = query.order_by(sort_column.desc())
#                 else:
#                     query = query.order_by(sort_column)
            
#             # Apply pagination to the query
#             roles = query.offset(skip).limit(limit).all()
#             # for role in roles:
#             #     role.permissions_groups_test
#             return roles
        
#         except Exception as e:
#             # Log the error (you might want to add proper logging)
#             # No need for db.rollback() since this is a read-only operation
#             raise HTTPException(status_code=500, detail=f"Error searching roles: {str(e)}")
    
#     @staticmethod
#     def create_role(db: Session, role: role_schemas.RoleInput) -> RoleModel:
#         """
#         Create a new role using the new structure.

#         Parameters:
#             db (Session): The database session.
#             role (role_schemas.RoleInput): The role data to create.

#         Returns:
#             RoleModel: The created role model instance.

#         Raises:
#             HTTPException: If there's an error during role creation.
#         """
#         try:
#             # Créer une nouvelle instance de rôle avec les champs fournis
#             db_role = RoleModel(
#                 name=role.name,
#                 description=role.description,
#                 is_default=False,
#                 active=True,
#                 category_permission_id=role.category_permission_id
#             )

#             db.add(db_role)
#             db.flush()

#             permission_ids = role.permissions_array

#             # Récupérer les permissions correspondantes
#             permissions = db.query(PermissionModel).filter(
#                 PermissionModel.id.in_(permission_ids)
#             ).all()

#             # Vérification que toutes les permissions existent
#             if len(permissions) != len(permission_ids):
#                 raise HTTPException(status_code=404, detail="One or more permissions not found")

#             # Vérification des catégories : mapping logique
#             CATEGORY_GROUPS = {
#                 PermissionsCategoryEnum.TLS_ADMIN: "TLS",
#                 PermissionsCategoryEnum.TLS_AGENT: "TLS",
#                 PermissionsCategoryEnum.SCHOOL_ADMIN: "SCHOOL"
#             }

#             role_group = CATEGORY_GROUPS.get(role.category_permission_id)
#             if not role_group:
#                 raise HTTPException(
#                     status_code=400,
#                     detail=f"Invalid role category: {role.category_permission_id}"
#                 )

#             for perm in permissions:
#                 perm_group = CATEGORY_GROUPS.get(perm.category_permission_id)
#                 if perm_group != role_group:
#                     raise HTTPException(
#                         status_code=400,
#                         detail=f"Permission {perm.id} does not belong to the role's category {role_group}"
#                     )

#             # Associer les permissions au rôle
#             db_role.permissions = permissions

#             db.commit()
#             db.refresh(db_role)
#             return db_role

#         except HTTPException as e:
#             db.rollback()
#             raise e  
#         except Exception as e:
#             db.rollback()
#             raise HTTPException(status_code=400, detail=str(e))

#     @staticmethod
#     def update_role(db: Session, role_id: int, role: role_schemas.RoleInput) -> RoleModel:
#         """
#         Update an existing role with new data and permissions.

#         Parameters:
#             db (Session): The database session.
#             role_id (int): The ID of the role to update.
#             role (role_schemas.RoleInput): The updated role data.

#         Returns:
#             RoleModel: The updated role instance.

#         Raises:
#             HTTPException: If the role is not found or if permissions are invalid.
#         """
#         try:
#             # Récupérer le rôle existant
#             db_role = db.query(RoleModel).filter(RoleModel.id == role_id).first()
#             if not db_role:
#                 raise HTTPException(status_code=404, detail="Role not found")

#             # Mettre à jour les champs de base
#             db_role.name = role.name
#             db_role.description = role.description
#             db_role.category_permission_id = role.category_permission_id

#             # Récupération des permissions
#             permission_ids = role.permissions_array
#             permissions = db.query(PermissionModel).filter(PermissionModel.id.in_(permission_ids)).all()

#             if len(permissions) != len(permission_ids):
#                 raise HTTPException(status_code=404, detail="One or more permissions not found")

#             # Vérification de cohérence des catégories
#             CATEGORY_GROUPS = {
#                 PermissionsCategoryEnum.TLS_ADMIN: "TLS",
#                 PermissionsCategoryEnum.TLS_AGENT: "TLS",
#                 PermissionsCategoryEnum.SCHOOL_ADMIN: "SCHOOL"
#             }

#             role_group = CATEGORY_GROUPS.get(role.category_permission_id)
#             if not role_group:
#                 raise HTTPException(
#                     status_code=400,
#                     detail=f"Invalid role category: {role.category_permission_id}"
#                 )

#             for perm in permissions:
#                 perm_group = CATEGORY_GROUPS.get(perm.category_permission_id)
#                 if perm_group != role_group:
#                     raise HTTPException(
#                         status_code=400,
#                         detail=f"Permission {perm.id} does not belong to the role's category {role_group}"
#                     )

#             # Mise à jour des permissions liées
#             db_role.permissions = permissions

#             db.commit()
#             db.refresh(db_role)
#             return db_role

#         except HTTPException as e:
#             db.rollback()
#             raise e
#         except Exception as e:
#             db.rollback()
#             raise HTTPException(status_code=400, detail=str(e))

#     @staticmethod
#     def get_roles(db: Session, skip: int = 0, limit: int = 5) -> List[RoleModel]:
#         """
#         Retrieve roles with optional pagination.
        
#         Parameters:
#             db (Session): The database session.
#             skip (int): Number of records to skip (default: 0).
#             limit (int): Maximum number of records to retrieve (default: 10).
            
#         Returns:
#             List[RoleModel]: List of role model instances.
            
#         Raises:
#             HTTPException: If there's an error during retrieval.
#         """
#         try:
#             # Query roles with pagination
#             query = db.query(RoleModel).offset(skip).limit(limit)
#             return query.all()
#         except Exception as e:
#             raise HTTPException(status_code=400, detail=str(e))


#     @staticmethod
#     def get_all_roles(db: Session) -> List[RoleModel]:
#         """
#         Retrieve all roles.
        
#         Parameters:
#             db (Session): The database session.
            
#         Returns:
#             List[RoleModel]: List of all role model instances.
            
#         Raises:
#             HTTPException: If there's an error during retrieval.
#         """
#         try:
#             # Query all roles
#             query = db.query(RoleModel)
#             return query.all()
#         except Exception as e:
#             raise HTTPException(status_code=400, detail=str(e))
        
        
#     @staticmethod
#     def get_all_by_category_permission_id(db: Session, category_permission_id: str) -> List[RoleModel]:
#         """
#         Retrieve all roles filtered by category_permission_id.
        
#         Parameters:
#             db (Session): The database session.
#             category_permission_id (str): The category permission ID to filter by.
            
#         Returns:
#             List[RoleModel]: List of role model instances with the specified category_permission_id.
            
#         Raises:
#             HTTPException: If there's an error during retrieval.
#         """
#         try:
#             # Query roles filtered by category_permission_id
#             query = db.query(RoleModel).filter(RoleModel.category_permission_id == category_permission_id)
#             return query.all()
#         except Exception as e:
#             raise HTTPException(status_code=400, detail=str(e))


#     @staticmethod
#     def get_roles_by_category_permission_id(
#         db: Session, 
#         skip: int = 0, 
#         limit: int = 5, 
#         category_permission_id: str = None
#     ) -> List[RoleModel]:
#         """
#         Retrieve roles with optional pagination, filtered by category_permission_id.
        
#         Parameters:
#             db (Session): The database session.
#             skip (int): Number of records to skip (default: 0).
#             limit (int): Maximum number of records to retrieve (default: 10).
#             category_permission_id (str, optional): The category permission ID to filter by.
            
#         Returns:
#             List[RoleModel]: List of role model instances with the specified category_permission_id.
            
#         Raises:
#             HTTPException: If there's an error during retrieval.
#         """
#         try:
#             # Query roles filtered by category_permission_id with pagination
#             query = db.query(RoleModel).filter(RoleModel.category_permission_id == category_permission_id)
#             query = query.offset(skip).limit(limit)
#             return query.all()
#         except Exception as e:
#             raise HTTPException(status_code=400, detail=str(e))


#     @staticmethod
#     def get_role(db: Session, role_id: int) -> RoleModel:
#         """
#         Retrieve a specific role by its ID.
        
#         Parameters:
#             db (Session): The database session.
#             role_id (int): The ID of the role to retrieve.
            
#         Returns:
#             RoleModel: The role model instance with the specified ID.
            
#         Raises:
#             HTTPException: If the role is not found or there's an error during retrieval.
#         """
#         try:
#             # Query a specific role by ID
#             db_role = db.query(RoleModel).filter(RoleModel.id == role_id).first()
#             if db_role is None:
#                 raise HTTPException(status_code=404, detail="Role not found")
#             return db_role
        
#         except HTTPException as e:
#             raise HTTPException(status_code=e.status_code, detail=e.detail)
#         except Exception as e:
#             raise HTTPException(status_code=400, detail=str(e))


#     @staticmethod
#     def get_active_roles(db: Session, skip: int = 0, limit: int = 5) -> List[RoleModel]:
#         """
#         Retrieve a list of active roles.
        
#         Parameters:
#             db (Session): The database session.
#             skip (int): Number of records to skip (default: 0).
#             limit (int): Maximum number of records to retrieve (default: 10).
            
#         Returns:
#             List[RoleModel]: List of active role model instances.
            
#         Raises:
#             HTTPException: If there's an error during retrieval.
#         """
#         try:
#             # Query active roles with pagination
#             query = db.query(RoleModel).offset(skip).limit(limit)
#             active_roles = query.filter(RoleModel.active == True).all()
#             return active_roles
#         except Exception as e:
#             raise HTTPException(status_code=400, detail=str(e))


#     @staticmethod
#     def get_disable_roles(db: Session, skip: int = 0, limit: int = 5) -> List[RoleModel]:
#         """
#         Retrieve a list of disabled roles.
        
#         Parameters:
#             db (Session): The database session.
#             skip (int): Number of records to skip (default: 0).
#             limit (int): Maximum number of records to retrieve (default: 10).
            
#         Returns:
#             List[RoleModel]: List of disabled role model instances.
            
#         Raises:
#             HTTPException: If there's an error during retrieval.
#         """
#         try:
#             # Query disabled roles with pagination
#             query = db.query(RoleModel).offset(skip).limit(limit)
#             disable_roles = query.filter(RoleModel.active == False).all()
#             return disable_roles
#         except Exception as e:
#             raise HTTPException(status_code=400, detail=str(e))

#     @staticmethod
#     def delete_role(db: Session, role_id: int) -> bool:
#         """
#         Delete a role by its ID.
        
#         Parameters:
#             db (Session): The database session.
#             role_id (int): The ID of the role to delete.
            
#         Returns:
#             bool: True if the role was successfully deleted.
            
#         Raises:
#             HTTPException: If the role is not found, is a default role, is referenced in other records,
#                           or there's an error during deletion.
#         """
#         try:
#             # Query the role to delete
#             db_role = db.query(RoleModel).filter_by(id=role_id).first()
#             if db_role is None:
#                 raise HTTPException(status_code=404, detail="Role not found")
            
#             # Check if it's a default role
#             if db_role.is_default:
#                 raise HTTPException(status_code=400, detail="Cannot delete default role, please set an other default role first")

#             # Check if the role is referenced in any other table (role_permissions or user_roles)
#             is_referenced = (
#                 # db.query(RolePermission).filter(RolePermission.c.role_id == role_id).first() or 
#                 db.query(user_roles).filter(user_roles.c.role_id == role_id).first()
#             )
            
#             if is_referenced:
#                 raise HTTPException(status_code=400, detail="Role is referenced in other records and cannot be deleted")

#             # Delete the role
#             db.delete(db_role)
#             # Commit the changes
#             db.commit()
#             return True
#         except HTTPException as e:
#             db.rollback()
#             raise e
#         except Exception as e:
#             # Rollback in case of error
#             db.rollback()
#             raise HTTPException(status_code=400, detail=str(e))


#     @staticmethod
#     def activate_role(db: Session, role_id: int) -> RoleModel:
#         """
#         Activate an existing role.
        
#         Parameters:
#             db (Session): The database session.
#             role_id (int): The ID of the role to activate.
            
#         Returns:
#             RoleModel: The activated role model instance.
            
#         Raises:
#             HTTPException: If the role is not found or there's an error during activation.
#         """
#         try:
#             # Query the role to activate
#             db_role = db.query(RoleModel).filter(RoleModel.id == role_id).first()
#             if db_role is None:
#                 raise HTTPException(status_code=404, detail="Role not found")
            
#             # Update the active field
#             db_role.active = True
#             # Commit the changes
#             db.commit()
#             # Refresh the instance to get any database-generated values
#             db.refresh(db_role)
#             return db_role
        
#         except HTTPException as e:
#             db.rollback()
#             raise e
#         except Exception as e:
#             # Rollback in case of error
#             db.rollback()
#             raise HTTPException(status_code=400, detail=str(e))


#     @staticmethod
#     def deactivate_role(db: Session, role_id: int) -> RoleModel:
#         """
#         Deactivate an existing role.
        
#         Parameters:
#             db (Session): The database session.
#             role_id (int): The ID of the role to deactivate.
            
#         Returns:
#             RoleModel: The deactivated role model instance.
            
#         Raises:
#             HTTPException: If the role is not found or there's an error during deactivation.
#         """
#         try:
#             # Query the role to deactivate
#             db_role = db.query(RoleModel).filter(RoleModel.id == role_id).first()
#             if db_role is None:
#                 raise HTTPException(status_code=404, detail="Role not found")
            
#             # Check if the role is already inactive
#             if not db_role.active:
#                 raise HTTPException(status_code=400, detail="Role is already inactive")
            
#             # Check if the role is default
#             if db_role.is_default:
#                 raise HTTPException(status_code=400, detail="Default roles cannot be deactivated")
            
#             # Update the active field
#             db_role.active = False
#             # Commit the changes
#             db.commit()
#             # Refresh the instance to get any database-generated values
#             db.refresh(db_role)
#             return db_role
        
#         except HTTPException as e:
#             db.rollback()
#             raise e
#         except Exception as e:
#             # Rollback in case of error
#             db.rollback()
#             raise HTTPException(status_code=400, detail=str(e))
        
#     @staticmethod
#     def set_default_role(db: Session, role_id: int) -> RoleModel:
#         """
#         Set a role as default for its category and remove default status from other roles.
#         """
#         try:
#             # Get the role to set as default
#             db_role = db.query(RoleModel).filter(RoleModel.id == role_id).first()
#             if not db_role:
#                 raise HTTPException(status_code=404, detail="Role not found")
            
#             if not db_role.active:
#                 raise HTTPException(status_code=400, detail="Cannot set inactive role as default")
                
#             if db_role.is_default:
#                 raise HTTPException(status_code=400, detail="Role is already default")
            
#             # Remove default status from all roles in the same category
#             db.query(RoleModel).filter(
#                 RoleModel.is_default == True,
#                 RoleModel.category_permission_id == db_role.category_permission_id
#             ).update({RoleModel.is_default: False})
            
#             # Set this role as default
#             db_role.is_default = True
#             db.commit()
#             db.refresh(db_role)
            
#             return db_role
        
#         except HTTPException as e:
#             db.rollback()
#             raise e
#         except Exception as e:
#             db.rollback()
#             raise HTTPException(status_code=400, detail=str(e))


#     @staticmethod
#     def update_role_permissions(db: Session, role_id: int, role_permissions_input: role_schemas.RolePermissionsIdsInput) -> RoleModel:
#         """
#         Update the permissions associated with a role.

#         New logic:
#         - role_permissions_input is expected to have:
#             • role_id: ID of the role to update.
#             • permissions: a list of permission IDs (List[str]) dedicated to the role.
#         - The function verifies that each permission's category_permission_id matches the role's category_permission_id.
#         - Then, it updates the role's permissions relationship accordingly.
        
#         Parameters:
#             db (Session): The SQLAlchemy database session.
#             role_permissions_input (role_schemas.RolePermissionsInput): An input object containing:
#                 - role_id: The ID of the role to update.
#                 - permissions: A list of permission IDs to assign to the role.
        
#         Returns:
#             RoleModel: The updated Role object if the operation is successful.
        
#         Raises:
#             HTTPException: If the role is not found, if one or more permissions do not exist,
#                         or if any permission's category does not match the role's category.
#         """
#         # Fetch the role by its ID
#         role = db.query(RoleModel).filter_by(id=role_id).first()
#         if not role:
#             raise HTTPException(status_code=404, detail="Role not found")
        
#         try:
#             # role_permissions_input.permissions is a list of permission IDs
#             permission_ids = role_permissions_input.permissions
            
#             # Fetch permissions matching these IDs
#             permissions = db.query(PermissionModel).filter(PermissionModel.id.in_(permission_ids)).all()
            
#             # Validate that all provided permission IDs exist
#             if len(permissions) != len(permission_ids):
#                 raise HTTPException(status_code=404, detail="One or more permissions not found")

#             # Créer un dictionnaire qui mappe chaque catégorie à son groupe
#             CATEGORY_GROUPS = {
#                 PermissionsCategoryEnum.TLS_ADMIN: "TLS",
#                 PermissionsCategoryEnum.TLS_AGENT: "TLS",
#                 PermissionsCategoryEnum.SCHOOL_ADMIN: "SCHOOL"
#             }

#             # Vérifier les permissions
#             role_group = CATEGORY_GROUPS.get(role.category_permission_id)
#             if role_group:
#                 for perm in permissions:
#                     if CATEGORY_GROUPS.get(perm.category_permission_id) != role_group:
#                         raise HTTPException(
#                             status_code=400, 
#                             detail=f"Permission {perm.id} does not belong to the role's category {role_group}"
#                         )
#             else:
#                 raise HTTPException(
#                     status_code=400, 
#                     detail=f"Role category {role.category_permission_id} not found"
#                 )
            
#             # Update the role's permissions relationship
#             role.permissions = permissions
#             # Commit the changes
#             db.commit()
#             # Refresh the instance to get any database-generated values
#             db.refresh(role)
#             return role
        
#         except HTTPException as e:
#             db.rollback()
#             raise e
#         except Exception as e:
#             # Rollback in case of error
#             db.rollback()
#             raise HTTPException(status_code=400, detail=str(e))


#     @staticmethod
#     def get_all_users_by_role_id(db: Session, role_id: int) -> List[UserModel]:
#         """
#         Retrieve all users associated with a specific role.
        
#         Parameters:
#             db (Session): The database session.
#             role_id (int): The ID of the role to get users for.
            
#         Returns:
#             List[UserModel]: List of user model instances associated with the role.
            
#         Raises:
#             HTTPException: If there's an error during retrieval.
#         """
#         try:
#             # Query users associated with the role
#             query = db.query(UserModel).join(user_roles, UserModel.id == user_roles.c.user_id).filter(user_roles.c.role_id == role_id)
#             return query.all()
#         except Exception as e:
#             raise HTTPException(status_code=400, detail=str(e))


#     @staticmethod
#     def get_users_by_role_id(db: Session, role_id: int, skip: int = 0, limit: int = 5) -> List[UserModel]:
#         """
#         Retrieve users associated with a specific role with optional pagination.
        
#         Parameters:
#             db (Session): The database session.
#             role_id (int): The ID of the role to get users for.
#             skip (int): Number of records to skip (default: 0).
#             limit (int): Maximum number of records to retrieve (default: 10).
            
#         Returns:
#             List[UserModel]: List of user model instances associated with the role.
            
#         Raises:
#             HTTPException: If there's an error during retrieval.
#         """
#         try:
#             # Query users associated with the role with pagination
#             query = db.query(UserModel).join(user_roles, UserModel.id == user_roles.c.user_id).filter(user_roles.c.role_id == role_id)
#             query = query.offset(skip).limit(limit)
#             return query.all()
#         except Exception as e:
#             raise HTTPException(status_code=400, detail=str(e))
        
#     @staticmethod
#     def migrate_users(db: Session, role_id: int, new_role_id: int):
#         """
#         Migrate users from one role to another.

#         If a user already has the new role, only the old one is removed.
#         If not, the new role is added, and the old one is removed.

#         Parameters:
#             db (Session): SQLAlchemy DB session.
#             role_id (int): Role to migrate users from.
#             new_role_id (int): Role to migrate users to.
#         """
#         try:
#             old_role = db.query(RoleModel).get(role_id)
#             if not old_role:
#                 raise HTTPException(status_code=404, detail="Old role not found")
            
#             # Précharger le nouveau rôle une seule fois
#             new_role = db.query(RoleModel).get(new_role_id)
#             if not new_role:
#                 raise HTTPException(status_code=404, detail="New role not found")

#             # Récupérer tous les utilisateurs qui ont l'ancien rôle
#             users = (
#                 db.query(UserModel)
#                 .join(user_roles, UserModel.id == user_roles.c.user_id)
#                 .filter(user_roles.c.role_id == role_id)
#                 .all()
#             )

#             for user in users:
#                 if not hasattr(user, 'roles'):
#                     continue  # sécurité

#                 role_ids = {r.id for r in user.roles}

#                 if new_role_id not in role_ids:
#                     user.roles.append(new_role)

#                 # Supprimer l'ancien rôle s’il est présent
#                 user.roles = [r for r in user.roles if r.id != role_id]

#             db.commit()
#             return users
#         except HTTPException as e:
#             db.rollback()
#             raise e
#         except Exception as e:
#             db.rollback()
#             raise HTTPException(status_code=400, detail=f"Erreur de migration : {str(e)}")
        
#     @staticmethod
#     def assign_role_to_user(db: Session, user_id: int, role_id: int) -> UserModel:
#         """
#         Assign a role to a user.
        
#         Parameters:
#             db (Session): SQLAlchemy DB session.
#             user_id (int): ID of the user to assign the role to.
#             role_id (int): ID of the role to assign.
        
#         Returns:
#             UserModel: The user model instance with the assigned role.
        
#         Raises:
#             HTTPException: If the user or role is not found.
#         """
#         try:
#             user = db.query(UserModel).get(user_id)
#             if not user:
#                 raise HTTPException(status_code=404, detail="User not found")
            
#             role = db.query(RoleModel).get(role_id)
#             if not role:
#                 raise HTTPException(status_code=404, detail="Role not found")
            
#             user.roles.append(role)
#             db.commit()
#             return user
#         except HTTPException as e:
#             db.rollback()
#             raise e
#         except Exception as e:
#             db.rollback()
#             raise HTTPException(status_code=400, detail=f"Assignation failed: {str(e)}") 
    
#     @staticmethod
#     def unassign_role_from_user(db: Session, user_id: int, role_id: int) -> UserModel:
#         """
#         Unassign a role from a user.
        
#         Parameters:
#             db (Session): SQLAlchemy DB session.
#             user_id (int): ID of the user to unassign the role from.
#             role_id (int): ID of the role to unassign.
        
#         Returns:
#             UserModel: The user model instance with the unassigned role.
        
#         Raises:
#             HTTPException: If the user or role is not found.
#         """
#         try:
#             user = db.query(UserModel).get(user_id)
#             if not user:
#                 raise HTTPException(status_code=404, detail="User not found")
            
#             role = db.query(RoleModel).get(role_id)
#             if not role:
#                 raise HTTPException(status_code=404, detail="Role not found")
            
#             user.roles = [r for r in user.roles if r.id != role_id]
#             db.commit()
#             return user
#         except HTTPException as e:
#             db.rollback()
#             raise e
#         except Exception as e:
#             db.rollback()
#             raise HTTPException(status_code=400, detail=f"Unassignation failed: {str(e)}")

#     @staticmethod
#     def assign_role_to_users(db: Session, role_id: int, user_ids: List[int]) -> List[UserModel]:
#         """
#         Assign a role to multiple users.
        
#         Parameters:
#             db (Session): SQLAlchemy DB session.
#             role_id (int): ID of the role to assign.
#             user_ids (List[int]): List of user IDs to assign the role to.
        
#         Returns:
#             List[UserModel]: List of user model instances with the assigned role.
        
#         Raises:
#             HTTPException: If the role or any user is not found.
#         """
#         try:
#             role = db.query(RoleModel).get(role_id)
#             if not role:
#                 raise HTTPException(status_code=404, detail="Role not found")
            
#             users = db.query(UserModel).filter(UserModel.id.in_(user_ids)).all()
#             if not users:
#                 raise HTTPException(status_code=404, detail="Users not found")
            
#             for user in users:
#                 user.roles.append(role)
#             db.commit()
#             return users
#         except HTTPException as e:
#             db.rollback()
#             raise e
#         except Exception as e:
#             db.rollback()
#             raise HTTPException(status_code=400, detail=f"Assignment failed: {str(e)}")
    
#     @staticmethod
#     def unassign_role_from_users(db: Session, role_id: int, user_ids: List[int]) -> List[UserModel]:
#         """
#         Unassign a role from multiple users.
        
#         Parameters:
#             db (Session): SQLAlchemy DB session.
#             role_id (int): ID of the role to unassign.
#             user_ids (List[int]): List of user IDs to unassign the role from.
        
#         Returns:
#             List[UserModel]: List of user model instances with the unassigned role.
        
#         Raises:
#             HTTPException: If the role or any user is not found.
#         """
#         try:
#             role = db.query(RoleModel).get(role_id)
#             if not role:
#                 raise HTTPException(status_code=404, detail="Role not found")
            
#             users = db.query(UserModel).filter(UserModel.id.in_(user_ids)).all()
#             if not users:
#                 raise HTTPException(status_code=404, detail="Users not found")
            
#             for user in users:
#                 user.roles = [r for r in user.roles if r.id != role_id]
#             db.commit()
#             return users
#         except HTTPException as e:
#             db.rollback()
#             raise e
#         except Exception as e:
#             db.rollback()
#             raise HTTPException(status_code=400, detail=f"Unassignment failed: {str(e)}")
            
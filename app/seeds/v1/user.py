from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models.v1.user import User
from app.models.v1.role import Role
from app.models.v1.permissions_category import PermissionsCategoryEnum
from app.models.v1.permission import Permission

def seed_super_admin_user(db: Session):
    try:
        email = "khalid.sahih@gmail.com"
        # Vérifier l'existence du rôle "Administrator role"
        admin_role = db.query(Role).filter_by(category_permission_id=PermissionsCategoryEnum.TLS_ADMIN).first()
        if not admin_role:
            raise HTTPException(status_code=404, detail="Administrator role not found.")

        # Vérifier si l'utilisateur existe déjà
        existing_user = db.query(User).filter_by(email=email).first()
        if not existing_user:
            super_admin = User(
                id=1,
                first_name="khalid",
                last_name="sahih",
                email=email,
                phone="+212617931565",
                address=None,
                password="$2b$12$quRtOj/HpAJquziW/zufLeBuCDsHQYrP28UYtSekRAQjUfUPl62TG",  # Pass@123
                profile=None,
                is_active=True,
                created_by_id=None,
                country_id=37,
                currency_id=None,
                school_id=None,
                roles=[admin_role]
            )
            db.add(super_admin)
            print("Super admin user created with Administrator role.")
        else:
            print("Super admin user already exists. Updating roles.")
            existing_user.roles = [admin_role]

        db.commit()
    except HTTPException as e:
        db.rollback()
        raise e
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
        

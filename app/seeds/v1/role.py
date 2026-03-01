from sqlalchemy.orm import Session
from app.models.v1.role import Role
from app.models.v1.permission import Permission
from app.models.v1.permissions_category import PermissionsCategory, PermissionsCategoryEnum

def seed_admin_role(db: Session):
    
    # Récupère toutes les permissions
    all_permissions = db.query(Permission)\
        .filter(Permission.category_permission_id == PermissionsCategoryEnum.TLS_ADMIN)\
        .all()
        
    # Vérifie si le rôle admin existe déjà
    existing = db.query(Role).filter_by(category_permission_id=PermissionsCategoryEnum.TLS_ADMIN).first()
    if existing:
        existing.permissions=all_permissions
        db.commit()
        print("Admin role already exists.")
        return

    

    # Crée le rôle admin
    admin_role = Role(
        name="Administrator role",
        description="Role with full access to all tls system permissions.",
        active=True,
        is_default=True,  # à ajuster selon ton besoin
        category_permission_id=PermissionsCategoryEnum.TLS_ADMIN,
        permissions=all_permissions  # associe toutes les permissions directement
    )

    db.add(admin_role)
    db.commit()
    print("Admin role with all permissions has been created.")
    
def seed_agent_role(db: Session):
    
    all_permissions = db.query(Permission)\
        .filter(Permission.category_permission_id == PermissionsCategoryEnum.TLS_AGENT)\
        .all()
        
    # Vérifie si le rôle admin existe déjà
    existing = db.query(Role).filter_by(category_permission_id = PermissionsCategoryEnum.TLS_AGENT).first()
    if existing:
        existing.permissions=all_permissions
        db.commit()
        print("Admin role already exists.")
        return

    

    # Crée le rôle admin
    admin_role = Role(
        name="Agent role",
        description="Role with full access to all tls agentsystem permissions.",
        active=True,
        is_default=True,  # à ajuster selon ton besoin
        category_permission_id=PermissionsCategoryEnum.TLS_AGENT,
        permissions=all_permissions  # associe toutes les permissions directement
    )

    db.add(admin_role)
    db.commit()
    print("Admin role with all permissions has been created.")

def seed_scholarship_organization_role(db: Session):
    
    # Récupère toutes les permissions
    all_permissions = db.query(Permission)\
        .filter(Permission.category_permission_id == PermissionsCategoryEnum.SCHOLARSHIP_ORGANIZATION)\
        .all()
        
    # Vérifie si le rôle Scholarship Organization existe déjà
    existing = db.query(Role).filter_by(category_permission_id=PermissionsCategoryEnum.SCHOLARSHIP_ORGANIZATION).first()
    if existing:
        existing.permissions=all_permissions
        db.commit()
        print("Scholarship Organization role already exists.")
        return

    

    # Crée le rôle Scholarship Organization
    scholarship_organization_role = Role(
        name="Scholarship Organization role",
        description="Role with full access to all Scholarship Organization permissions.",
        active=True,
        is_default=True,  # à ajuster selon ton besoin
        category_permission_id=PermissionsCategoryEnum.SCHOLARSHIP_ORGANIZATION,
        permissions=all_permissions  # associe toutes les permissions directement
    )

    db.add(scholarship_organization_role)
    db.commit()
    print("Scholarship Organization role with all permissions has been created.")
    
def seed_ministry_role(db: Session):
    
    # Récupère toutes les permissions
    all_permissions = db.query(Permission)\
        .filter(Permission.category_permission_id == PermissionsCategoryEnum.MINISTRY)\
        .all()
        
    # Vérifie si le rôle Ministry existe déjà
    existing = db.query(Role).filter_by(category_permission_id=PermissionsCategoryEnum.MINISTRY).first()
    if existing:
        existing.permissions=all_permissions
        db.commit()
        print("Ministry role already exists.")
        return

    

    # Crée le rôle Ministry
    ministry_role = Role(
        name="Ministry role",
        description="Role with full access to all Ministry permissions.",
        active=True,
        is_default=True,  # à ajuster selon ton besoin
        category_permission_id=PermissionsCategoryEnum.MINISTRY,
        permissions=all_permissions  # associe toutes les permissions directement
    )

    db.add(ministry_role)
    db.commit()
    print("Ministry role with all permissions has been created.")
   
def seed_embassy_role(db: Session):
    
    # Récupère toutes les permissions
    all_permissions = db.query(Permission)\
        .filter(Permission.category_permission_id == PermissionsCategoryEnum.EMBASSY)\
        .all()
        
    # Vérifie si le rôle Embassy existe déjà
    existing = db.query(Role).filter_by(category_permission_id=PermissionsCategoryEnum.EMBASSY).first()
    if existing:
        existing.permissions=all_permissions
        db.commit()
        print("Embassy role already exists.")
        return

    

    # Crée le rôle Embassy
    embassy_role = Role(
        name="Embassy role",
        description="Role with full access to all Embassy permissions.",
        active=True,
        is_default=True,  # à ajuster selon ton besoin
        category_permission_id=PermissionsCategoryEnum.EMBASSY,
        permissions=all_permissions  # associe toutes les permissions directement
    )

    db.add(embassy_role)
    db.commit()
    print("Embassy role with all permissions has been created.")
   
def seed_school_role(db: Session):
    
    all_permissions = db.query(Permission)\
        .filter(Permission.category_permission_id == PermissionsCategoryEnum.SCHOOL_ADMIN)\
        .all()
        
    # Vérifie si le rôle admin existe déjà
    existing = db.query(Role).filter_by(category_permission_id=PermissionsCategoryEnum.SCHOOL_ADMIN).first()
    if existing:
        existing.permissions=all_permissions
        db.commit()
        print("Admin role already exists.")
        return

    # Crée le rôle admin
    admin_role = Role(
        name="School role",
        description="Role with full access to all school system permissions.",
        active=True,
        is_default=True,  # à ajuster selon ton besoin
        category_permission_id=PermissionsCategoryEnum.SCHOOL_ADMIN,
        permissions=all_permissions  # associe toutes les permissions directement
    )

    db.add(admin_role)
    db.commit()
    print("Admin role with all permissions has been created.")

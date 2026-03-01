from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.seeds.v1.city import seed_cities
from app.seeds.v1.country import seed_countries
from app.seeds.v1.nationality import seed_nationalities
from app.seeds.v1.default_template_letter import seed_default_template_letters
from app.seeds.v1.notification_setting import seed_notification_settings
from app.seeds.v1.permission import seed_permissions
from app.seeds.v1.permissions_categorie import seed_permissions_categories
from app.seeds.v1.permissions_groupe import seed_permissions_groupes
from app.seeds.v1.role import (
    seed_admin_role, seed_agent_role, seed_school_role, seed_scholarship_organization_role,seed_ministry_role,seed_embassy_role)
from app.seeds.v1.school_site import seed_school_sites_all
from app.seeds.v1.schools import seed_universities_morocco
from app.seeds.v1.session import seed_sessions
from app.seeds.v1.settings import seed_settings
from app.seeds.v1.tag_template_letter import seed_tags
from app.seeds.v1.user import seed_super_admin_user
from app.seeds.v1.certificate import seed_certificates
from app.seeds.v1.education_levels import seed_education_levels
from app.seeds.v1.notification import migrate_notifications
from app.utils.database import get_db


router = APIRouter(prefix="/setup")


@router.get("/notification")
def migrate_notifications_route(db: Session = Depends(get_db)):
    """
    Migrer les notifications existantes vers un nouveau format.
    
    Cette fonction exécute une opération de migration des notifications
    pour les adapter à un nouveau schéma de base de données.
    
    Args:
        db (Session): Session SQLAlchemy pour accès à la base de données.
    
    Returns:
        dict: Message de confirmation avec statut {'message': 'Migration completed successfully.'}
    
    Raises:
        HTTPException:
            - 500: En cas d'erreur interne du serveur pendant la migration
    """
    try:
        migrate_notifications(db)  
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"message": "Migration completed successfully."}

@router.get("/role_permissions")
def setup(db: Session = Depends(get_db)):
    """
    Initialiser les rôles et permissions du système.
    
    Cette fonction seed la base de données avec :
    - Les catégories de permissions
    - Les groupes de permissions
    - Les permissions individuelles
    - Les rôles prédéfinis (admin, agent, école, etc.)
    
    Args:
        db (Session): Session SQLAlchemy pour accès à la base de données.
    
    Returns:
        dict: Message de confirmation avec statut {'message': 'Setup completed successfully.'}
    
    Raises:
        HTTPException:
            - 500: En cas d'erreur pendant l'initialisation des données
    """
    try:
        
        seed_permissions_categories(db)
        seed_permissions_groupes(db)
        seed_permissions(db)
        seed_admin_role(db)
        seed_agent_role(db)
        seed_school_role(db)
        seed_scholarship_organization_role(db)
        seed_ministry_role(db)
        seed_embassy_role(db)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    return {"message": "Setup completed successfully."}


@router.get("/")
def setup(db: Session = Depends(get_db)):
    """
    Initialiser l'ensemble des données de base du système.
    
    Cette fonction complète seed la base de données avec toutes les données
    nécessaires au fonctionnement initial de l'application, incluant :
    - Pays, villes et nationalités
    - Paramètres de notification
    - Sessions académiques
    - Permissions et rôles
    - Utilisateur super admin
    - Paramètres généraux
    - Certificats et niveaux d'éducation
    - Lettres types et tags
    
    Args:
        db (Session): Session SQLAlchemy pour accès à la base de données.
    
    Returns:
        dict: Message de confirmation avec statut {'message': 'Setup completed successfully.'}
    
    Raises:
        HTTPException:
            - 500: En cas d'erreur pendant l'initialisation des données
    """
    try:
        seed_countries(db)
        seed_cities(db)
        seed_nationalities(db)
        seed_notification_settings(db)
        seed_sessions(db)
        seed_permissions_categories(db)
        seed_permissions_groupes(db)
        seed_permissions(db)
        seed_admin_role(db)
        seed_agent_role(db)
        seed_school_role(db)
        seed_scholarship_organization_role(db)
        seed_ministry_role(db)
        seed_embassy_role(db)
        # seed_universities_morocco(db)
        # seed_school_sites_all(db)
        seed_super_admin_user(db)
        seed_settings(db)
        seed_certificates(db)
        seed_education_levels(db)
        seed_default_template_letters(db)
        seed_tags(db)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    return {"message": "Setup completed successfully."}

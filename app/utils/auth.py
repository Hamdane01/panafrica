from datetime import timedelta, datetime
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from app.utils.config import settings
from app.utils.enums.permissions_enum import PermissionEnum
from app.utils.security import create_access_token, create_refresh_token, verify_access_token, verify_password
from app.services.v1 import user_service, student_service
from app.schemas.v1 import Token
from typing import List, Optional
from app.utils.database import get_db

# OAuth2 password flow pour la gestion des tokens JWT (tokenUrl correspond à l'URL de login)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)

def get_current_user(
    token: str = None,  # Token optionnel
    db: Session = Depends(get_db),
):
    """
    DÉSACTIVÉ - Plus d'authentification requise.
    Retourne None pour permettre l'accès public.
    """
    return None  # Plus de vérification d'utilisateur

def get_current_student(
    token: str = None,  # Token optionnel  
    db: Session = Depends(get_db),
):
    """
    DÉSACTIVÉ - Plus d'authentification requise.
    Retourne None pour permettre l'accès public.
    """
    return None  # Plus de vérification d'étudiant

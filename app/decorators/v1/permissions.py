import logging
from fastapi import HTTPException, status
from functools import wraps
from typing import List, Set, Tuple, Callable, Any, Union
import inspect
from sqlalchemy.orm import Session
from app.models.v1.user import User
from app.utils.enums.permissions_enum import PermissionEnum 
from typing import Optional

# Optional: Configure logging for internal errors
# logging.basicConfig(level=logging.WARNING)
# logger = logging.getLogger(__name__)

def require_permissions(
    required_permissions: List[PermissionEnum],
    _or: bool = False,
    return_list: bool = False
) -> Callable:
    """
    DÉSACTIVÉ - Plus aucune vérification de permissions requise.
    L'API est maintenant publique.
    """
    def decorator(func: Callable) -> Callable:
        return func  # Retourne la fonction sans aucune modification
    return decorator

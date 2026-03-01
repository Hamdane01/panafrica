from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.decorators.v1.disable_route import disable_route
from app.decorators.v1.permissions import require_permissions
from app.services.v1 import default_template_letter_service
from app.schemas.v1 import default_template_letter as default_template_letter_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.database import get_db
from app.utils.auth import get_current_user
from app.utils.enums.permissions_enum import PermissionEnum
from app.models.v1.template_letter import TemplateLetterType

router = APIRouter(prefix="/default_template_letters", tags=["Default Template Letter"])

@router.post(
    "/", 
    response_model=default_template_letter_schemas.DefaultTemplateLetterOutput
)
@require_permissions([PermissionEnum.CREATE_DEFAULT_TEMPLATE_LETTER])
@disable_route()
def create_default_template_letter(
    data: default_template_letter_schemas.DefaultTemplateLetterInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user),
):
    """
    Crée un nouveau modèle de lettre par défaut dans le système.
    
    Cette fonction permet aux administrateurs de créer des modèles de lettres prédéfinis.
    La route est désactivée par défaut (@disable_route) pour contrôle.
    Nécessite la permission CREATE_DEFAULT_TEMPLATE_LETTER.
    
    Args:
        data (DefaultTemplateLetterInput): Données du modèle contenant :
            - ref (TemplateEnum): Référence unique du modèle
            - content (str): Contenu HTML du modèle
            - variables (List[str]): Variables disponibles dans le template
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié (doit avoir les permissions).
    
    Returns:
        DefaultTemplateLetterOutput: Le modèle créé avec son ID et métadonnées.
    
    Raises:
        HTTPException:
            - 400: Si les données sont invalides
            - 401: Si non authentifié
            - 403: Si permissions insuffisantes
            - 409: Si le modèle existe déjà
    """
    return default_template_letter_service.DefaultTemplateLetterService.create_default_template(
        db=db, 
        data=data
    )

@router.get(
    "/", 
    response_model=List[default_template_letter_schemas.DefaultTemplateLetterOutput]
)
@require_permissions([PermissionEnum.READ_DEFAULT_TEMPLATE_LETTER])
def read_default_template_letters(
    skip: Optional[int] = Query(0, description="Nombre d'enregistrements à ignorer"),
    limit: Optional[int] = Query(100, description="Nombre maximum d'enregistrements à retourner"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère la liste des modèles de lettres par défaut avec pagination.
    
    Retourne tous les modèles disponibles dans le système.
    Nécessite la permission READ_DEFAULT_TEMPLATE_LETTER.
    
    Args:
        skip (int, optional): Nombre d'enregistrements à sauter (pagination).
        limit (int, optional): Nombre maximum d'enregistrements à retourner.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        List[DefaultTemplateLetterOutput]: Liste paginée des modèles.
    
    Raises:
        HTTPException:
            - 401: Si non authentifié
            - 403: Si permissions insuffisantes
    """
    return default_template_letter_service.DefaultTemplateLetterService.get_default_templates(
        db=db, 
        skip=skip, 
        limit=limit
    )

@router.get(
    "/byRef/{ref}", 
    response_model=default_template_letter_schemas.DefaultTemplateLetterOutput
)
@require_permissions([PermissionEnum.READ_DEFAULT_TEMPLATE_LETTER])
def read_default_template_letter(
    ref: default_template_letter_schemas.TemplateEnum,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère un modèle de lettre par défaut par sa référence.
    
    Permet d'obtenir un modèle spécifique via son identifiant unique (TemplateEnum).
    Nécessite la permission READ_DEFAULT_TEMPLATE_LETTER.
    
    Args:
        ref (TemplateEnum): Référence du modèle (enum : CONFIRMATION, REJECTION, etc.)
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        DefaultTemplateLetterOutput: Le modèle correspondant à la référence.
    
    Raises:
        HTTPException:
            - 401: Si non authentifié
            - 403: Si permissions insuffisantes
            - 404: Si le modèle n'existe pas
    """
    return default_template_letter_service.DefaultTemplateLetterService.get_default_template(
        db=db, 
        ref=ref
    )
    
@router.get(
    "/{id}",
    response_model=default_template_letter_schemas.DefaultTemplateLetterOutput
)
@require_permissions([PermissionEnum.READ_DEFAULT_TEMPLATE_LETTER, PermissionEnum.READ_TEMPLATE_LETTER], _or=True)
def read_default_template_letter(
    id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupère un modèle de lettre par défaut par son ID.
    
    Permet d'obtenir un modèle spécifique via son ID en base de données.
    Nécessite soit READ_DEFAULT_TEMPLATE_LETTER soit READ_TEMPLATE_LETTER.
    
    Args:
        id (int): ID unique du modèle en base de données.
        db (Session): Session SQLAlchemy pour accès DB.
        current_user (User): Utilisateur authentifié.
    
    Returns:
        DefaultTemplateLetterOutput: Le modèle correspondant à l'ID.
    
    Raises:
        HTTPException:
            - 401: Si non authentifié
            - 403: Si permissions insuffisantes
            - 404: Si le modèle n'existe pas
    """
    return default_template_letter_service.DefaultTemplateLetterService.get_default_template_by_id(
        db=db,
        id=id
    )


@router.get(
    "/type/{template_type}",
    response_model=default_template_letter_schemas.DefaultTemplateLetterOutput
)
@require_permissions([PermissionEnum.READ_DEFAULT_TEMPLATE_LETTER])
def read_default_template_by_type(
    template_type: default_template_letter_schemas.TemplateEnum,
    template_letter_type: TemplateLetterType = Query(..., description="Type de template letter (e.g. EMAIL, SMS)"),
    db: Session = Depends(get_db)
):
    """
    Récupère un default template letter par son type et le type de template letter.

    **Endpoint:** `GET /default_template_letters/type/{template_type}`

    **Paramètres:**
    - **template_type** (*TemplateEnum*): Le type du default template (issu de TemplateEnum).
    - **template_letter_type** (*TemplateLetterType*): Type du template letter associé (EMAIL, SMS, etc.).
    - **db** (*Session*): Session de base de données.

    **Retourne:** Le default template letter correspondant.
    """
    return default_template_letter_service.DefaultTemplateLetterService.get_default_template_by_type(
        db=db, 
        template_type=template_type, 
        template_letter_type=template_letter_type
    )

# @router.put(
#     "/{id}",
#     response_model=default_template_letter_schemas.DefaultTemplateLetterOutput
# )
# @require_permissions([PermissionEnum.UPDATE_DEFAULT_TEMPLATE_LETTER])
# def update_default_template_letter(
#     id: int,
#     data: default_template_letter_schemas.DefaultTemplateLetterInput,
#     db: Session = Depends(get_db)
# ):
#     """
#     Met à jour un default template letter existant.

#     **Endpoint:** `PUT /default_template_letters/{default_template_id}`

#     **Paramètres:**
#     - **default_template_id** (*TemplateEnum*): L'identifiant (issu de TemplateEnum) du default template à mettre à jour.
#     - **data** (*DefaultTemplateLetterInput*): Nouvelles données du default template.
#     - **db** (*Session*): Session de base de données.

#     **Retourne:** Le default template mis à jour.
#     """
#     return default_template_letter_service.DefaultTemplateLetterService.update_default_template(
#         db=db, 
#         id=id, 
#         data=data
#     )
    

@router.put(
    "/{id}/{template_letter_id}",
    response_model=default_template_letter_schemas.DefaultTemplateLetterOutput
)
@require_permissions([PermissionEnum.UPDATE_DEFAULT_TEMPLATE_LETTER])
def update_default_template_letter(
    id: int,
    template_letter_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Met à jour un default template letter existant.

    **Endpoint:** `PUT /default_template_letters/{default_template_id}`

    **Paramètres:**
    - **default_template_id** (*TemplateEnum*): L'identifiant (issu de TemplateEnum) du default template à mettre à jour.
    - **data** (*DefaultTemplateLetterInput*): Nouvelles données du default template.
    - **db** (*Session*): Session de base de données.

    **Retourne:** Le default template mis à jour.
    """
    return default_template_letter_service.DefaultTemplateLetterService.update_default_template(
        db=db, 
        id=id, 
        template_letter_id=template_letter_id
    )

@router.delete("/{default_template_id}")
@require_permissions([PermissionEnum.DELETE_DEFAULT_TEMPLATE_LETTER])
@disable_route()
def delete_default_template_letter(
    default_template_id: default_template_letter_schemas.TemplateEnum,
    db: Session = Depends(get_db)
):
    """
    Supprime un default template letter par son identifiant.

    **Endpoint:** `DELETE /default_template_letters/{default_template_id}`

    **Paramètres:**
    - **default_template_id** (*TemplateEnum*): L'identifiant (issu de TemplateEnum) du default template à supprimer.
    - **db** (*Session*): Session de base de données.

    **Retourne:** Confirmation de la suppression.
    """
    return default_template_letter_service.DefaultTemplateLetterService.delete_default_template(
        db=db, 
        default_template_id=default_template_id
    )

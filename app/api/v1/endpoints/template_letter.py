from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.decorators.v1.permissions import require_permissions
from app.models.v1.template_letter import TemplateLetterType
from app.services.v1.template_letter_service import TemplateLetterService
from app.schemas.v1 import template_letter as template_letter_schemas
from app.schemas.v1 import user as user_schemas
from app.utils.database import get_db
from app.utils.auth import get_current_user
from app.utils.enums.permissions_enum import PermissionEnum

router = APIRouter(prefix="/template_letters", tags=["Template Letter"])

@router.post("/", response_model=template_letter_schemas.TemplateLetterOutput)
@require_permissions([PermissionEnum.CREATE_TEMPLATE_LETTER])
def create_template_letter(
    data: template_letter_schemas.TemplateLetterInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Créer un nouveau modèle de lettre.

    Cet endpoint permet de créer un template de lettre standardisé
    qui pourra être utilisé ultérieurement. Nécessite CREATE_TEMPLATE_LETTER.

    Args:
        data (TemplateLetterInput): 
            Objet contenant:
            - name (str): Nom unique du template
            - content (str): Contenu avec variables
            - template_type (TemplateLetterType): Type de lettre
            - variables (List[str]): Variables disponibles
            - is_active (bool): Si le template est utilisable
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        TemplateLetterOutput: 
            Template créé contenant:
            - id (int): ID unique
            - name (str): Nom du template
            - created_at (datetime): Date de création
            - created_by (int): ID du créateur

    Raises:
        HTTPException:
            - 400: Données invalides
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 409: Nom déjà utilisé
            - 422: Erreur de validation
    """
    return TemplateLetterService.create_template(db=db, template_data=data)

@router.get("/", response_model=template_letter_schemas.TemplateLetterListResponse)
@require_permissions([PermissionEnum.READ_TEMPLATE_LETTER])
def read_template_letters(
    search: Optional[str] = Query(None, description="Terme de recherche pour filtrer les templates"),
    template_letter_type: Optional[TemplateLetterType] = Query(None, description="Type de template"),
    skip: Optional[int] = Query(0, description="Nombre d'enregistrements à ignorer"),
    limit: Optional[int] = Query(100, description="Nombre maximum d'enregistrements à retourner"),
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Lister les templates de lettres avec pagination.

    Cet endpoint retourne tous les templates disponibles
    avec possibilité de filtrage et pagination. Nécessite READ_TEMPLATE_LETTER.

    Args:
        search (Optional[str]): 
            Terme de recherche pour filtrer par nom
        template_letter_type (Optional[TemplateLetterType]): 
            Type de template (RECOMMENDATION, ACCEPTANCE, etc.)
        skip (Optional[int]): 
            Nombre d'enregistrements à sauter (pagination)
        limit (Optional[int]): 
            Nombre maximum d'enregistrements à retourner
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        TemplateLetterListResponse: 
            Objet contenant:
            - templates (List[TemplateLetterOutput]): Liste des templates
            - total (int): Nombre total de templates
            - skip (int): Offset appliqué
            - limit (int): Limite appliquée

    Raises:
        HTTPException:
            - 401: Non authentifié
            - 403: Permissions insuffisantes
            - 500: Erreur serveur interne
    """
    return TemplateLetterService.get_templates(db=db, search=search, skip=skip, limit=limit, template_letter_type=template_letter_type)

@router.get("/{template_letter_id}", response_model=template_letter_schemas.TemplateLetterOutput)
@require_permissions([PermissionEnum.READ_TEMPLATE_LETTER])
def read_template_letter(
    template_letter_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Récupérer un template de lettre spécifique.

    Cet endpoint permet d'obtenir les détails complets d'un template
    en utilisant son identifiant unique. Nécessite READ_TEMPLATE_LETTER.

    Args:
        template_letter_id (int): 
            ID du template (>0)
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        TemplateLetterOutput: 
            Template contenant:
            - id (int): ID unique
            - name (str): Nom du template
            - content (str): Contenu avec variables
            - template_type (TemplateLetterType): Type de lettre
            - variables (List[str]): Variables disponibles
            - created_at (datetime): Date de création

    Raises:
        HTTPException:
            - 403: Permissions insuffisantes
            - 404: Template non trouvé
            - 500: Erreur serveur interne
    """
    return TemplateLetterService.get_template(db=db, template_letter_id=template_letter_id)

@router.put("/{template_letter_id}", response_model=template_letter_schemas.TemplateLetterOutput)
@require_permissions([PermissionEnum.UPDATE_TEMPLATE_LETTER])
def update_template_letter(
    template_letter_id: int,
    data: template_letter_schemas.TemplateLetterInput,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Mettre à jour un template de lettre existant.

    Cet endpoint permet de modifier un template existant
    tout en conservant son historique. Nécessite UPDATE_TEMPLATE_LETTER.

    Args:
        template_letter_id (int): 
            ID du template à modifier (>0)
        data (TemplateLetterInput): 
            Nouvelles données contenant:
            - name (str): Nouveau nom
            - content (str): Nouveau contenu
            - template_type (TemplateLetterType): Nouveau type
            - variables (List[str]): Nouvelles variables
            - is_active (bool): Nouvel état
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        TemplateLetterOutput: 
            Template mis à jour avec:
            - Toutes les nouvelles valeurs
            - updated_at (datetime): Date de modification
            - updated_by (int): ID du modificateur

    Raises:
        HTTPException:
            - 400: Données invalides
            - 403: Permissions insuffisantes
            - 404: Template non trouvé
            - 409: Nouveau nom déjà utilisé
            - 422: Erreur de validation
    """
    return TemplateLetterService.update_template(db=db, template_id=template_letter_id, template_data=data)

@router.delete("/{template_letter_id}")
@require_permissions([PermissionEnum.DELETE_TEMPLATE_LETTER])
def delete_template_letter(
    template_letter_id: int,
    db: Session = Depends(get_db),
    current_user: user_schemas.User = Depends(get_current_user)
):
    """
    Supprimer définitivement un template de lettre.

    Cet endpoint permet de supprimer un template existant
    et toutes ses versions associées. Nécessite DELETE_TEMPLATE_LETTER.

    Args:
        template_letter_id (int): 
            ID du template à supprimer (>0)
        db (Session): 
            Session de base de données
        current_user (User): 
            Utilisateur authentifié

    Returns:
        dict: 
            Message de confirmation contenant:
            - message (str): "Template supprimé avec succès"
            - template_id (int): ID du template supprimé
            - deleted_at (datetime): Date de suppression
            - deleted_by (int): ID de l'utilisateur

    Raises:
        HTTPException:
            - 403: Permissions insuffisantes
            - 404: Template non trouvé
            - 500: Erreur serveur interne
    """
    return TemplateLetterService.delete_template(db=db, template_id=template_letter_id)

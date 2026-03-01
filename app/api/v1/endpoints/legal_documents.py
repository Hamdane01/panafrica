from fastapi import APIRouter, Depends, HTTPException, Query, Path
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional
from app.utils.database import get_db

from app.decorators.v1.permissions import require_permissions
from app.utils.auth import get_current_user

from app.models.v1.legal_document import LegalType, LegalAudience, LegalDocument as LegalDocumentModel
from app.schemas.v1 import legal_document as legal_document_schemas
from app.services.v1 import legal_document_service
from app.utils.enums.permissions_enum import PermissionEnum


router = APIRouter(prefix="/legal-documents", tags=["Legal Documents"])

@router.get("/", response_model=legal_document_schemas.LegalDocument)
def get_legal_document(
    type: LegalType = Query(..., description="Type of document: 'terms' for Terms & Conditions or 'privacy' for Privacy Policy."),
    audience: LegalAudience = Query(..., description="Target audience of the document: 'school' or 'student'."),
    db: Session = Depends(get_db),
):
    """
    Récupère le dernier document légal par type et audience.
    
    Cette fonction retourne la version la plus récente d'un document légal
    (Conditions Générales d'Utilisation ou Politique de Confidentialité)
    pour une audience spécifique (école ou étudiant).
    
    Args:
        type (LegalType): Type du document légal :
            - 'terms' pour les Conditions Générales
            - 'privacy' pour la Politique de Confidentialité
        audience (LegalAudience): Audience cible du document :
            - 'school' pour les écoles
            - 'student' pour les étudiants
        db (Session): Session de base de données SQLAlchemy.
    
    Returns:
        LegalDocument: Document léval correspondant avec tous ses détails.
    
    Raises:
        HTTPException:
            - 404 si aucun document correspondant n'est trouvé
    """
    document = legal_document_service.get_legal_document(db=db, type=type, audience=audience)
    if not document:
        raise HTTPException(status_code=404, detail="Legal document not found.")
    return document


@router.put("/", response_model=legal_document_schemas.LegalDocument)
@require_permissions([PermissionEnum.UPDATE_PRIVACY_POLICY, PermissionEnum.UPDATE_TERMS_CONDITIONS], _or=True)
def update_legal_document(
    legal_document_request: legal_document_schemas.LegalDocumentInput = ...,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    Met à jour le contenu et/ou la version d'un document légal.
    
    Cette fonction permet de modifier un document légal existant.
    Seuls les utilisateurs avec les permissions appropriées peuvent
    effectuer cette action (mise à jour des CGU ou politique de confidentialité).
    
    Args:
        legal_document_request (LegalDocumentInput): Contient les modifications :
            - document_id: Identifiant du document à modifier
            - content: Nouveau contenu du document (optionnel)
            - version: Nouvelle version du document (optionnel)
        db (Session): Session de base de données SQLAlchemy.
        current_user (dict): Utilisateur actuellement authentifié.
    
    Returns:
        LegalDocument: Document légal mis à jour avec les nouvelles informations.
    
    Raises:
        HTTPException:
            - 404 si le document n'est pas trouvé
            - 400 en cas d'erreur lors de la mise à jour
            - 401 si l'utilisateur n'est pas authentifié
            - 403 si l'utilisateur n'a pas les permissions nécessaires
    """
    document = legal_document_service.update_legal_document(
        db=db,
        legal_document_request=legal_document_request
    )
    if not document:
        raise HTTPException(status_code=404, detail="Legal document not found.")
    return document
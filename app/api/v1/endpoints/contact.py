# app/api/v1/endpoints/contact.py

from fastapi import APIRouter, Depends, Request, HTTPException
from app.schemas.v1 import contact as contact_schemas
from app.services.v1.contact_service import ContactService
from app.utils.ecaptcha_verifier import verify_challenge
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/contact")

@router.post(
    "/send",
    response_model=contact_schemas.ContactMessageResponse,
    summary="Envoyer un message de contact",
    description="Permet d'envoyer un message de contact avec vérification reCAPTCHA"
)
async def send_contact_message(
    request: Request,
    contact_input: contact_schemas.ContactMessageInput
) -> contact_schemas.ContactMessageResponse:
    """
    Envoie un message de contact avec vérification reCAPTCHA v3.
    
    Ce endpoint sécurisé permet aux utilisateurs d'envoyer des messages de contact
    tout en protégeant contre les abus et les spams grâce à l'intégration reCAPTCHA.
    
    Args:
        request (Request): Objet Request de FastAPI pour accéder aux métadonnées.
        contact_input (ContactMessageInput): Données du message contenant :
            - full_name (str): Nom complet de l'expéditeur
            - email (EmailStr): Adresse email valide
            - subject (str): Sujet du message
            - message (str): Contenu détaillé
            - recaptcha_token (str): Jeton reCAPTCHA v3
    
    Returns:
        ContactMessageResponse: Réponse standardisée contenant :
            - success (bool): Statut de l'opération
            - message (str): Message descriptif
            - recaptcha_score (float): Score reCAPTCHA obtenu
    
    Raises:
        HTTPException:
            - 400: Si le jeton reCAPTCHA est invalide ou le score trop bas
            - 500: En cas d'erreur interne du serveur
    """
    try:
        # Vérification reCAPTCHA
        recaptcha_result = await verify_challenge(
            token=contact_input.recaptcha_token,
            min_score=0.4,  # Score plus souple pour les contacts
            client_ip=request.client.host if request.client else None
        )
        
        if not recaptcha_result.is_valid or not recaptcha_result.meets_score_threshold:
            raise HTTPException(
                status_code=400,
                detail={
                    "success": False,
                    "message": "Vérification de sécurité échouée. Veuillez réessayer.",
                    "code": "RECAPTCHA_FAILED",
                    "recaptcha_score": recaptcha_result.score
                }
            )
        
        # Collecte des métadonnées
        client_ip = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
        
        # Traitement du message de contact avec envoi immédiat
        result = await ContactService.process_contact_message(
            contact_data=contact_input,
            client_ip=client_ip,
            user_agent=user_agent,
            recaptcha_score=recaptcha_result.score
        )
        
        logger.info(f"Message de contact traité avec succès - Email: {contact_input.email}, Score: {recaptcha_result.score}")
        
        return contact_schemas.ContactMessageResponse(
            success=True,
            message="Votre message a été envoyé avec succès. Nous vous répondrons dans les plus brefs délais.",
            recaptcha_score=recaptcha_result.score
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors de l'envoi du message de contact: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "message": "Une erreur est survenue lors de l'envoi de votre message. Veuillez réessayer.",
                "code": "INTERNAL_ERROR"
            }
        )

@router.get(
    "/health",
    summary="Vérifier l'état du service de contact",
    description="Endpoint de santé pour vérifier que le service de contact fonctionne"
)
async def contact_health_check():
    """
    Vérifie l'état de santé des services dépendants pour les contacts.
    
    Ce endpoint permet de monitorer :
    - La connexion au service reCAPTCHA
    - La configuration SMTP pour l'envoi d'emails
    - L'accès à la base de données des messages
    
    Returns:
        dict: Statut de santé contenant :
            - status (str): 'healthy', 'degraded' ou 'unhealthy'
            - timestamp (str): Horodatage du check
            - services (dict): Détail par service
    
    Raises:
        Exception: En cas d'erreur non gérée, retourne un statut 'unhealthy'
    """
    try:
        health_status = await ContactService.check_service_health()
        return {
            "status": "healthy" if health_status["all_services_ok"] else "degraded",
            "timestamp": health_status["timestamp"],
            "services": health_status["services"]
        }
    except Exception as e:
        logger.error(f"Erreur lors du check de santé: {str(e)}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }
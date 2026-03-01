# app/services/v1/contact_service.py

from fastapi import BackgroundTasks, HTTPException
from app.schemas.v1 import contact as contact_schemas
from app.tasks_services.v1.services.email_service import EmailService
from app.utils.config import settings
import logging
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)

class ContactService:
    """Service pour gérer les messages de contact sans base de données"""
    
    @staticmethod
    async def process_contact_message(
        contact_data: contact_schemas.ContactMessageInput,
        client_ip: str = None,
        user_agent: str = None,
        recaptcha_score: float = None,
        background_tasks: BackgroundTasks = None
    ) -> dict:
        """
        Traite un message de contact et envoie les emails immédiatement
        
        Args:
            contact_data: Données du message de contact
            client_ip: Adresse IP du client
            user_agent: User agent du navigateur
            recaptcha_score: Score reCAPTCHA
            background_tasks: Non utilisé (conservé pour compatibilité)
            
        Returns:
            dict: Résultat du traitement
        """
        try:
            # Génération d'un ID unique pour le message
            message_id = str(uuid.uuid4())
            
            # Validation des données
            ContactService._validate_contact_data(contact_data)
            
            # Création de l'objet message enrichi
            enriched_message = {
                "id": message_id,
                "full_name": contact_data.full_name,
                "email": contact_data.email,
                "subject": contact_data.subject,
                "message": contact_data.message,
                "client_ip": client_ip,
                "user_agent": user_agent,
                "recaptcha_score": recaptcha_score,
                "timestamp": datetime.now().isoformat(),
                "processed_at": datetime.now()
            }
            
            # Envoi immédiat des emails
            await ContactService._send_contact_emails_immediately(enriched_message)
            
            logger.info(f"Message de contact traité avec l'ID: {message_id}")
            
            return {
                "success": True,
                "message_id": message_id,
                "processed_at": enriched_message["processed_at"]
            }
            
        except Exception as e:
            logger.error(f"Erreur lors du traitement du message de contact: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail="Erreur lors du traitement du message"
            )
    
    @staticmethod
    def _validate_contact_data(contact_data: contact_schemas.ContactMessageInput):
        """
        Valide les données du message de contact
        
        Args:
            contact_data: Données à valider
            
        Raises:
            HTTPException: Si les données ne sont pas valides
        """
        # Validation du nom
        if len(contact_data.full_name.strip()) < 2:
            raise HTTPException(
                status_code=400,
                detail="Le nom doit contenir au moins 2 caractères"
            )
        
        # Validation du sujet
        if len(contact_data.subject.strip()) < 5:
            raise HTTPException(
                status_code=400,
                detail="Le sujet doit contenir au moins 5 caractères"
            )
        
        # Validation du message
        if len(contact_data.message.strip()) < 10:
            raise HTTPException(
                status_code=400,
                detail="Le message doit contenir au moins 10 caractères"
            )
        
        # Validation de mots interdits (basique)
        forbidden_words = ['spam', 'viagra', 'casino', 'bitcoin']
        message_lower = contact_data.message.lower()
        
        for word in forbidden_words:
            if word in message_lower:
                logger.warning(f"Message suspect détecté avec le mot: {word}")
                raise HTTPException(
                    status_code=400,
                    detail="Votre message contient du contenu non autorisé"
                )
    
    @staticmethod
    async def _send_contact_emails_immediately(message_data: dict):
        """
        Envoie immédiatement les emails de notification (sans Celery)
        
        Args:
            message_data: Données du message enrichi
        """
        try:
            email_service = EmailService()
            
            # Email de confirmation à l'expéditeur
            confirmation_subject = f"Confirmation de réception - {message_data['subject']}"
            confirmation_message = ContactService._generate_confirmation_email(message_data)
            
            try:
                email_service.send_email(
                    recipient_email=message_data['email'],
                    subject=confirmation_subject,
                    message=confirmation_message,
                    content_type='html'
                )
                logger.info(f"Email de confirmation envoyé à {message_data['email']}")
            except Exception as e:
                logger.error(f"Erreur envoi confirmation à {message_data['email']}: {str(e)}")
            
            # Email de notification au service client
            notification_subject = f"Nouveau message de contact - {message_data['subject']}"
            notification_message = ContactService._generate_notification_email(message_data)
            
            try:
                email_service.send_email(
                    recipient_email=settings.CONTACT_RECEPTION_EMAIL,
                    subject=notification_subject,
                    message=notification_message,
                    content_type='html'
                )
                logger.info(f"Email de notification envoyé à {settings.CONTACT_RECEPTION_EMAIL}")
            except Exception as e:
                logger.error(f"Erreur envoi notification: {str(e)}")
            
            logger.info(f"Emails envoyés immédiatement pour le message ID: {message_data['id']}")
            
        except Exception as e:
            logger.error(f"Erreur lors de l'envoi immédiat des emails: {str(e)}")
            # Ne pas faire échouer la requête si l'email échoue
            pass
    
    @staticmethod
    def _generate_confirmation_email(message_data: dict) -> str:
        """
        Génère l'email de confirmation pour l'expéditeur
        
        Args:
            message_data: Données du message
            
        Returns:
            str: Contenu HTML de l'email
        """
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Confirmation de réception</title>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; text-align: center; border-radius: 5px 5px 0 0; }}
                .content {{ background: #f9f9f9; padding: 20px; border-radius: 0 0 5px 5px; }}
                .message-box {{ background: white; padding: 15px; border-left: 4px solid #667eea; margin: 15px 0; }}
                .footer {{ text-align: center; color: #666; font-size: 12px; margin-top: 20px; }}
                .success {{ color: #28a745; font-weight: bold; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🎓 Panafrica Campus</h1>
                    <h2>Confirmation de réception</h2>
                </div>
                <div class="content">
                    <p>Bonjour <strong>{message_data['full_name']}</strong>,</p>
                    
                    <p class="success">✅ Nous avons bien reçu votre message et vous remercions de nous avoir contactés.</p>
                    
                    <div class="message-box">
                        <h3>📋 Récapitulatif de votre message :</h3>
                        <p><strong>Sujet :</strong> {message_data['subject']}</p>
                        <p><strong>Date d'envoi :</strong> {datetime.fromisoformat(message_data['timestamp']).strftime('%d/%m/%Y à %H:%M')}</p>
                        <p><strong>Référence :</strong> #{message_data['id'][:8]}</p>
                        <hr style="margin: 15px 0;">
                        <p><strong>Votre message :</strong></p>
                        <p style="font-style: italic; background: #f8f9fa; padding: 10px; border-radius: 3px;">{message_data['message']}</p>
                    </div>
                    
                    <div style="background: #d4edda; border: 1px solid #c3e6cb; border-radius: 5px; padding: 15px; margin: 20px 0;">
                        <h4 style="color: #155724; margin-top: 0;">⏰ Prochaines étapes :</h4>
                        <ul style="color: #155724;">
                            <li>Notre équipe examinera votre demande</li>
                            <li>Vous recevrez une réponse sous 24 à 48 heures</li>
                            <li>Pour toute urgence, contactez-nous directement par téléphone</li>
                        </ul>
                    </div>
                    
                    <p>Merci de votre confiance,<br>
                    <strong>L'équipe Panafrica Campus</strong></p>
                </div>
                <div class="footer">
                    <p>© {datetime.now().year} Panafrica Campus - Tous droits réservés</p>
                    <p>📧 Cet email a été envoyé automatiquement suite à votre demande de contact</p>
                </div>
            </div>
        </body>
        </html>
        """
    
    @staticmethod
    def _generate_notification_email(message_data: dict) -> str:
        """
        Génère l'email de notification pour le service client
        
        Args:
            message_data: Données du message
            
        Returns:
            str: Contenu HTML de l'email
        """
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Nouveau message de contact</title>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 700px; margin: 0 auto; padding: 20px; }}
                .header {{ background: #dc3545; color: white; padding: 20px; text-align: center; border-radius: 5px 5px 0 0; }}
                .content {{ background: #f8f9fa; padding: 20px; border-radius: 0 0 5px 5px; }}
                .info-box {{ background: white; padding: 15px; border: 1px solid #dee2e6; margin: 15px 0; border-radius: 5px; }}
                .urgent {{ background: #fff3cd; border: 1px solid #ffeaa7; color: #856404; padding: 15px; border-radius: 5px; margin: 15px 0; }}
                .score {{ color: #28a745; font-weight: bold; }}
                table {{ width: 100%; border-collapse: collapse; margin: 15px 0; }}
                th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #dee2e6; }}
                th {{ background-color: #e9ecef; font-weight: bold; width: 30%; }}
                .message-content {{ background: #f8f9fa; padding: 20px; border-radius: 5px; white-space: pre-wrap; font-family: Georgia, serif; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Nouveau Message de Contact</h1>
                    <p style="margin: 0; opacity: 0.9;">Panafrica Campus - Service Client</p>
                </div>
                <div class="content">
                    <div class="urgent">
                        <strong>ACTION REQUISE :</strong> Nouveau message de contact à traiter dans les 24-48 heures
                    </div>
                    
                    <h2>Détails du contact</h2>
                    
                    <table>
                        <tr>
                            <th>Nom complet</th>
                            <td><strong>{message_data['full_name']}</strong></td>
                        </tr>
                        <tr>
                            <th>Email</th>
                            <td><a href="mailto:{message_data['email']}" style="color: #007bff; text-decoration: none;">{message_data['email']}</a></td>
                        </tr>
                        <tr>
                            <th>Sujet</th>
                            <td><strong style="color: #dc3545;">{message_data['subject']}</strong></td>
                        </tr>
                        <tr>
                            <th>Date de réception</th>
                            <td>{datetime.fromisoformat(message_data['timestamp']).strftime('%d/%m/%Y à %H:%M:%S')}</td>
                        </tr>
                        <tr>
                            <th>Adresse IP</th>
                            <td><code>{message_data.get('client_ip', 'Non disponible')}</code></td>
                        </tr>
                        <tr>
                            <th>Score reCAPTCHA</th>
                            <td class="score">{message_data.get('recaptcha_score', 'Non disponible')} / 1.0</td>
                        </tr>
                        <tr>
                            <th>Référence</th>
                            <td><code>#{message_data['id']}</code></td>
                        </tr>
                    </table>
                    
                    <div class="info-box">
                        <h3>Message du client :</h3>
                        <div class="message-content">{message_data['message']}</div>
                    </div>
                    
                    <div class="info-box" style="background: #e3f2fd; border-color: #90caf9;">
                        <h4 style="color: #1565c0; margin-top: 0;">📋 Instructions de traitement :</h4>
                        <ol style="color: #1565c0;">
                            <li><strong>Répondre rapidement :</strong> Accusé de réception dans les 2 heures</li>
                            <li><strong>Analyse :</strong> Catégoriser la demande (info, support, commercial)</li>
                            <li><strong>Suivi :</strong> Assigner à l'équipe appropriée si nécessaire</li>
                            <li><strong>Réponse complète :</strong> Sous 24-48 heures maximum</li>
                        </ol>
                    </div>
                    
                    <div style="text-align: center; margin-top: 30px;">
                        <a href="mailto:{message_data['email']}?subject=Re: {message_data['subject']}" 
                           style="background: #007bff; color: white; padding: 12px 25px; text-decoration: none; border-radius: 5px; font-weight: bold;">
                            Répondre maintenant
                        </a>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
    
    @staticmethod
    async def check_service_health() -> dict:
        """
        Vérifie l'état de santé du service de contact
        
        Returns:
            dict: État de santé des services
        """
        try:
            from app.utils.recaptcha_verifier import get_recaptcha_config
            
            # Vérifier la configuration reCAPTCHA
            recaptcha_config = get_recaptcha_config()
            
            # Vérifier la configuration email
            email_config_ok = bool(
                settings.MAIL_HOST and 
                settings.MAIL_USERNAME and 
                settings.CONTACT_RECEPTION_EMAIL
            )
            
            services_status = {
                "recaptcha": {
                    "status": "ok" if recaptcha_config.get("site_key") != "your-site-key-here" else "not_configured",
                    "dev_mode": recaptcha_config.get("dev_mode"),
                    "min_score": recaptcha_config.get("min_score")
                },
                "email": {
                    "status": "ok" if email_config_ok else "not_configured",
                    "smtp_host": settings.MAIL_HOST if email_config_ok else "not_set",
                    "reception_email": getattr(settings, 'CONTACT_RECEPTION_EMAIL', 'not_set')
                }
            }
            
            all_services_ok = all(
                service["status"] == "ok" 
                for service in services_status.values()
            )
            
            return {
                "all_services_ok": all_services_ok,
                "timestamp": datetime.now().isoformat(),
                "services": services_status
            }
            
        except Exception as e:
            logger.error(f"Erreur lors du check de santé: {str(e)}")
            return {
                "all_services_ok": False,
                "timestamp": datetime.now().isoformat(),
                "error": str(e),
                "services": {}
            }
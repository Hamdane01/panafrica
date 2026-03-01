from celery import shared_task
from app.tasks_services.v1.services.email_service import EmailService
import logging

logger = logging.getLogger(__name__)

@shared_task(bind=True)
def send_email_task(self, recipient_email, subject, message, content_type='plain'):
    try:
        # Appel du service email pour envoyer l'email
        email_service = EmailService()
        email_service.send_email(recipient_email, subject, message, content_type)
        logger.info(f"Email envoyé à {recipient_email} avec le sujet '{subject}'")
    except Exception as e:
        logger.error(f"Erreur lors de l'envoi de l'email à {recipient_email}: {str(e)}")
        raise self.retry(exc=e)

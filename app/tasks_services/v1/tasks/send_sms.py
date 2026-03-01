from celery import shared_task
from app.tasks_services.v1.services.sms_service import SmsService
import logging

logger = logging.getLogger(__name__)

@shared_task(bind=True)
def send_sms_task(self, recipient_number, message):
    try:
        # Appel du service SMS pour envoyer le SMS
        sms_service = SmsService()
        sms_service.send_sms(recipient_number, message)
        logger.info(f"SMS envoyé à {recipient_number} avec le message '{message}'")
    except Exception as e:
        logger.error(f"Erreur lors de l'envoi du SMS à {recipient_number}: {str(e)}")
        raise self.retry(exc=e)

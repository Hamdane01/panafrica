import requests
import logging
from celery import shared_task
from app.utils.config import settings


logger = logging.getLogger(__name__)

class SmsService:
    def __init__(self, api_key, sender='MITTO SMS'):
        self.api_key = api_key
        self.sender = sender
        self.url = "https://rest.mittoapi.net/sms"
        self.headers = {
            "X-Mitto-API-Key": self.api_key,
            "Content-Type": "application/json"
        }

    def send_sms(self, to, message):
        payload = {
            "from": self.sender,
            "to": to,
            "text": message
        }

        try:
            response = requests.post(self.url, headers=self.headers, json=payload)
            response.raise_for_status()
            logger.info(f"SMS sent successfully: {response.json()}")
            return response.json()  # You can also return the response if needed.
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to send SMS: {e}")
            raise Exception(f"Failed to send SMS: {e}")

# Définition de la tâche Celery
@shared_task(bind=True)
def send_sms_task(self, recipient_number, message):
    try:
        api_key = settings.MITTO_API_KEY
        sms_service = SmsService(api_key=api_key)  
        sms_service.send_sms(recipient_number, message)
        logger.info(f"SMS envoyé à {recipient_number} avec le message '{message}'")
    except Exception as e:
        logger.error(f"Erreur lors de l'envoi du SMS à {recipient_number}: {str(e)}")
        raise self.retry(exc=e)

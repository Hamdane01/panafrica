import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.utils.config import settings
import logging

logger = logging.getLogger(__name__)


class EmailService:
    def __init__(self):
        self.smtp_server = settings.MAIL_HOST
        self.smtp_port = int(settings.MAIL_PORT)
        self.sender_email = settings.MAIL_USERNAME
        self.password = settings.MAIL_PASSWORD

    def send_email(self, recipient_email, subject, message, content_type='plain'):
        try:
            # Création du message email
            msg = MIMEMultipart()
            msg['From'] = f"{settings.APP_NAME} <{self.sender_email}>"
            msg['To'] = recipient_email
            msg['Subject'] = subject
            if content_type != 'html' and content_type != 'plain':
                return

            msg.attach(MIMEText(message, content_type))

            # Connexion au serveur SMTP et envoi de l'email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()  # Sécurisation de la connexion
                server.login(self.sender_email, self.password)
                server.sendmail(self.sender_email, recipient_email, msg.as_string())

            logger.info(f"Email envoyé à {recipient_email} avec le sujet '{subject}'")

        except Exception as e:
            logger.error(f"Erreur lors de l'envoi de l'email à {recipient_email}: {str(e)}")
            raise e

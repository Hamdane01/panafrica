import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.utils.config import settings
from fastapi import HTTPException
import requests
import logging

logger = logging.getLogger(__name__)

def send_email( email: str, subject: str, body: str, content_type='plain'):
    from app.tasks_services.v1.tasks.send_email import send_email_task
    send_email_task.apply_async(args=[email, subject, body, content_type])
    # Fetch SMTP credentials from environment variables
    # smtp_host = settings.MAIL_HOST
    # smtp_port = int(settings.MAIL_PORT)
    # smtp_username = settings.MAIL_USERNAME
    # smtp_password = settings.MAIL_PASSWORD

    # # Create the email
    # msg = MIMEMultipart()
    # msg['From'] = smtp_username
    # msg['To'] = email
    # msg['Subject'] = subject
    # msg.attach(MIMEText(body, 'plain'))

    # try:
    #     # Connect to the SMTP server
    #     with smtplib.SMTP(smtp_host, smtp_port) as server:
    #         server.starttls()  # Secure the connection
    #         server.login(smtp_username, smtp_password)  # Log in to your account
    #         server.send_message(msg)  # Send the email
    # except Exception as e:
    #     raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")


def send_sms(to, message):
    url = "https://rest.mittoapi.net/sms"
    headers = {
        "X-Mitto-API-Key": settings.MITTO_API_KEY,
        "Content-Type": "application/json"
    }
    payload = {
        "from": "MITTO SMS",
        "to": to,
        "text": message
        }

    try:
        response = requests.post(url, headers=headers,json=payload)
        response.raise_for_status()
        logger.info(f"SMS sent successfully: {response.json()}")
        print("SMS sent successfully:", response.json())
    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to send SMS: {e}")
        print("Failed to send SMS:", e)
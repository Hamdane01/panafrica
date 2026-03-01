from celery import Celery
from app.utils.config import settings
from celery.schedules import crontab

# Définir l'application Celery
celery_app = Celery("tasks_services")



# Configuration de Celery
celery_app.conf.update(
    broker_url=f"amqp://{settings.RABBITMQ_USER}:{settings.RABBITMQ_PASSWORD}@{settings.RABBITMQ_HOST}/{settings.RABBITMQ_VHOST}",
    result_backend=f"rpc://{settings.RABBITMQ_USER}:{settings.RABBITMQ_PASSWORD}@{settings.RABBITMQ_HOST}/{settings.RABBITMQ_VHOST}",
    task_serializer="json",  # Sérialisation des tâches
    result_serializer="json",  # Sérialisation des résultats
    accept_content=["json"],  # Contenu accepté
    timezone="UTC",  # Zone horaire
    enable_utc=True,  # UTC activé
    broker_connection_retry_on_startup=True
)

# Planification des tâches avec Celery Beat
celery_app.conf.beat_schedule = {
    "cancel-expired-applications-daily": {
        "task": "app.tasks_services.v1.tasks.cancel_expired_applications.cancel_expired_applications_task",
        'schedule': crontab(minute=0, hour=0),  # Runs every day at midnight
    },
}

# Configuration des imports de tâches (corriger le format du chemin)
celery_app.conf.update(
    imports=["app.tasks_services.v1.tasks"]
)

# Autodiscover des tâches dans les modules spécifiés
celery_app.autodiscover_tasks(["app.tasks_services.v1.tasks"])

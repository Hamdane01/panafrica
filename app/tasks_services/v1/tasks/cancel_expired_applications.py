from app.utils.celery_config import celery_app
from celery import shared_task
from app.services.v1.student_filiere_service import cancel_expired_applications
from fastapi import Depends
from app.utils.database import SessionLocal

    
import logging

logger = logging.getLogger(__name__)
logger.info("Cancel expired applications task has started.")

@celery_app.task
def cancel_expired_applications_task():
    logger.info("Cancel expired applications task has started.")
    db = SessionLocal()
    try:
        return cancel_expired_applications(db)
    finally:
        db.close()
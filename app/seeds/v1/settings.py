from datetime import datetime
from sqlalchemy.orm import Session
from app.models.v1.setting import Setting

def seed_settings(db: Session):
    setting_data = {
        "id": 1,
        "company_name": "Campus Afrique",
        "logo": "15b0c532-55e1-4eec-b0f8-43dfe134d9d3.png",
        "email": "hajarlmz@gmail.com",
        "phone": "+212639155308",
        "address": None,
        "interview_required": True,
        "maximum_request_number": 5,
        "student_response_deadline": 7,
        "institution_validation_deadline": 7,
        "session_id": 1,
        "created_at": datetime(2024, 9, 19, 12, 10, 47, 435151),
        "updated_at": datetime(2025, 2, 14, 11, 43, 42, 39344),
    }
    
    existing = db.query(Setting).filter(Setting.id == setting_data["id"]).first()
    if not existing:
        db.add(Setting(**setting_data))
    db.commit()

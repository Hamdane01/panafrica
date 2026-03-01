from sqlalchemy.orm import Session
from app.models.v1.session import Session as SessionModel

def seed_sessions(db: Session):
    sessions_data = [
        {"id": 1, "name": "2024-2025"},
        {"id": 2, "name": "2025-2026"},
    ]
    
    for session_data in sessions_data:
        # Utiliser query.filter(...).first() pour vérifier l'existence
        existing = db.query(SessionModel).filter(SessionModel.id == session_data["id"]).first()
        if not existing:
            db.add(SessionModel(**session_data))
    
    db.commit()

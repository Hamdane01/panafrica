from sqlalchemy.orm import Session
from app.models.v1.education_level import EducationLevel


def seed_education_levels(db: Session):
    education_levels_data = [
        {
            "name": "Master's Degree",
            "order": 4,
            "level": "Bac+5",
            "id": 4,
            "created_at": "2024-09-19T12:29:07.932654",
            "updated_at": "2024-09-25T10:40:59.780521",
        },
        {
            "name": "Bachelor's Degree",
            "order": 3,
            "level": "Bac+3",
            "id": 3,
            "created_at": "2024-09-19T12:28:51.795893",
            "updated_at": "2024-09-25T10:41:18.021028",
        },
        {
            "name": "Associate's Degree (BTS, DUT)",
            "order": 2,
            "level": "Bac+2",
            "id": 2,
            "created_at": "2024-09-19T12:28:32.839480",
            "updated_at": "2024-09-25T10:41:31.948624",
        },
        {
            "name": "Baccalauréat",
            "order": 1,
            "level": "Bac",
            "id": 1,
            "created_at": "2024-09-19T12:28:20.865588",
            "updated_at": "2024-09-25T10:41:48.302367",
        },
    ]

    for education_level in education_levels_data:
        existing = (
            db.query(EducationLevel)
            .filter(EducationLevel.level == education_level["level"])
            .first()
        )
        if not existing:
            db.add(EducationLevel(**education_level))

    db.commit()

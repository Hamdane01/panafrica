from sqlalchemy.orm import Session
from app.models.v1.permissions_category import (
    PermissionsCategory,
    PermissionsCategoryEnum,
)


def seed_permissions_categories(db: Session):
    # List of permission categories to be seeded
    categories_data = [
        {
            "id": PermissionsCategoryEnum.TLS_ADMIN,
            "name": "TLS Admin",
            "description": "TLS system administrator",
            "hierarchy_level": 1,
        },
        {
            "id": PermissionsCategoryEnum.TLS_AGENT,
            "name": "TLS Agent",
            "description": "TLS system agent",
            "hierarchy_level": 2,
        },
        {
            "id": PermissionsCategoryEnum.SCHOOL_ADMIN,
            "name": "School Administrator",
            "description": "Administrator for schools",
            "hierarchy_level": 3,
        },
        {
            "id": PermissionsCategoryEnum.SCHOLARSHIP_ORGANIZATION,
            "name": "Scholarship Organization User",
            "description": "User for Scholarship Organization",
            "hierarchy_level": 4,
        },
        {
            "id": PermissionsCategoryEnum.MINISTRY,
            "name": "Ministry User",
            "description": "User for Ministry",
            "hierarchy_level": 5,
        },
        {
            "id": PermissionsCategoryEnum.EMBASSY,
            "name": "Ministry User",
            "description": "User for Embassy",
            "hierarchy_level": 6,
        },
    ]

    for category in categories_data:
        existing = (
            db.query(PermissionsCategory)
            .filter(PermissionsCategory.id == category["id"])
            .first()
        )
        if not existing:
            db.add(PermissionsCategory(**category))
    db.commit()

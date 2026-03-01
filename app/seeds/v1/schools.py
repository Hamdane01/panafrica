from sqlalchemy.orm import Session
from app.models.v1.school import School, Type

def seed_universities_morocco(db: Session):
    universities_data = [
        {
            "id": 1,
            "name": "University Mohammed V",
            "type": Type.public,
            "website": "www.um5.ac.ma",
            "logo": None,
            "description": "A major public university located in Rabat, known as a leading center for research and innovation.",
            "year_founded": 1957,
        },
        {
            "id": 2,
            "name": "University Hassan II",
            "type": Type.public,
            "website": "www.uh2.ac.ma",
            "logo": None,
            "description": "A renowned public university in Casablanca, recognized for its technical and scientific programs.",
            "year_founded": 1971,
        },
        {
            "id": 3,
            "name": "University Hassan I",
            "type": Type.public,
            "website": "www.uh1.ac.ma",  # Fictitious example
            "logo": None,
            "description": "A public university located in Settat, offering a wide range of high-quality programs.",
            "year_founded": 1995,
        },
        {
            "id": 4,
            "name": "University Cadi Ayyad",
            "type": Type.public,
            "website": "www.uca.ma",
            "logo": None,
            "description": "A leading public university based in Marrakech, well known for its research programs.",
            "year_founded": 1978,
        },
        {
            "id": 5,
            "name": "University Ibn Tofail",
            "type": Type.public,
            "website": "www.uit.ac.ma",
            "logo": None,
            "description": "A public university located in Kenitra, recognized for the diversity of its academic offerings.",
            "year_founded": 1989,
        },
    ]

    for uni in universities_data:
        existing = db.query(School).filter(School.id == uni["id"]).first()
        if not existing:
            db.add(School(**uni))

    db.commit()


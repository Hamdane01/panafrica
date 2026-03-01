from sqlalchemy.orm import Session
from app.models.v1.certificate import Certificate


def seed_certificates(db: Session):
    certificates_data = [
        {
            "title": "Attestation d'inscription",
            "body": "Nous soussigné, <strong>{school_site_name}</strong>, attestons par la présente que <strong>{designation} {student_name}</strong>, titulaire du C.I.N : <strong>{identity_number}</strong> Né(e) le <strong>{date_of_birth}</strong> au <strong>{birth_place}</strong>, est inscrit(e) à notre institut le <strong>{issue_date}</strong> sur la liste des Etudiants de la filière <strong>{filiere_name}</strong> Niveau <strong>{training_level}</strong> , Année de formation <strong>{session}</strong>.",
            "footer": "This certificate is issued by {school_site_name} on behalf of the Registrar’s Office. For verification, please contact the administration at {email} or call {phone}.",
            "id": 2,
            "issue_date": "2024-10-12",
            "short_name":"registration_certificate",
            "created_at": "2024-09-19T12:29:07.932654",
            "updated_at": "2024-09-25T10:40:59.780521",
        }
    ]

    for certificate in certificates_data:
        existing = (
            db.query(Certificate)
            .filter(Certificate.short_name == certificate["short_name"])
            .first()
        )
        if not existing:
            db.add(Certificate(**certificate))

    db.commit()

from sqlalchemy.orm import Session
from app.models.v1.tag_template_letter import TagTemplateLetter
from app.models.v1.default_template_letter import DefaultTemplateLetter
from app.models.v1.template_letter import TemplateLetterType
from app.utils.enums.template_enum import TemplateEnum


def seed_tags(db: Session):
    seed_tags_confirmation_registration_student(db)
    seed_tags_welcome_registration_student(db)
    seed_tags_reset_pass_student(db)
    seed_tags_reset_success_student(db)
    seed_tags_request_created_school_admin(db)
    seed_tags_reset_pass_school_admin(db)
    seed_tags_welcome_registration_school_admin(db)
    seed_tags_account_access_school_admin(db)
    seed_tags_reject_document_student(db)
    seed_tags_accept_document_student(db)

def seed_tags_confirmation_registration_student(db: Session):
    ref = TemplateEnum.CONFIRMATION_REGISTRATION_STUDENT

    default_tpls = db.query(DefaultTemplateLetter).filter_by(ref=ref, template_letter_type=TemplateLetterType.EMAIL).all()
    if len(default_tpls) == 0:
        raise Exception(f"DefaultTemplateLetter with ref '{ref}' not found")

    tags_data = [
        {
            "tag": "first_name",
            "name": "Prénom",
            "description": "Prénom de l'étudiant",
        },
        {
            "tag": "last_name",
            "name": "Nom",
            "description": "Nom de l'étudiant",
        },
        {
            "tag": "email",
            "name": "Email",
            "description": "Adresse email de l'étudiant",
        },
        {
            "tag": "phone",
            "name": "Téléphone",
            "description": "Numéro de téléphone de l'étudiant",
        },
        {
            "tag": "gender",
            "name": "Genre",
            "description": "Genre de l'étudiant (Homme / Femme)",
        },
        {
            "tag": "link",
            "name": "Lien",
            "description": "Lien personnalisé pour l'étudiant",
        },
        {
            "tag": "date_envoi",
            "name": "Date d'envoi",
            "description": "Date d'envoi du message (format JJ/MM/AAAA)",
        },
        {
            "tag": "hour_envoi",
            "name": "Heure d'envoi",
            "description": "Heure d'envoi du message (format HH:MM)",
        },
    ]
    
    for default_tpl in default_tpls:
        for tag in tags_data:
            existing = db.query(TagTemplateLetter).filter_by(
                tag=tag["tag"], default_template_letter_id=default_tpl.id
            ).first()

            if existing:
                existing.name = tag["name"]
                existing.description = tag["description"]
            else:
                db.add(TagTemplateLetter(
                    **tag,
                    default_template_letter_id=default_tpl.id
                ))

    db.commit()
    
    default_tpls = db.query(DefaultTemplateLetter).filter_by(ref=ref, template_letter_type=TemplateLetterType.SMS).all()
    if len(default_tpls) == 0:
        raise Exception(f"DefaultTemplateLetter with ref '{ref}' not found")

    tags_data = [
        {
            "tag": "first_name",
            "name": "Prénom",
            "description": "Prénom de l'étudiant",
        },
        {
            "tag": "last_name",
            "name": "Nom",
            "description": "Nom de l'étudiant",
        },
        {
            "tag": "email",
            "name": "Email",
            "description": "Adresse email de l'étudiant",
        },
        {
            "tag": "phone",
            "name": "Téléphone",
            "description": "Numéro de téléphone de l'étudiant",
        },
        {
            "tag": "gender",
            "name": "Genre",
            "description": "Genre de l'étudiant (Homme / Femme)",
        },
        {
            "tag": "sms_code",
            "name": "code de vérification",
            "description": "code de vérification pour l'étudiant",
        },
        {
            "tag": "date_envoi",
            "name": "Date d'envoi",
            "description": "Date d'envoi du message (format JJ/MM/AAAA)",
        },
        {
            "tag": "hour_envoi",
            "name": "Heure d'envoi",
            "description": "Heure d'envoi du message (format HH:MM)",
        },
    ]
    
    for default_tpl in default_tpls:
        for tag in tags_data:
            existing = db.query(TagTemplateLetter).filter_by(
                tag=tag["tag"], default_template_letter_id=default_tpl.id
            ).first()

            if existing:
                existing.name = tag["name"]
                existing.description = tag["description"]
            else:
                db.add(TagTemplateLetter(
                    **tag,
                    default_template_letter_id=default_tpl.id
                ))

    db.commit()
    
def seed_tags_welcome_registration_student(db: Session):
    ref = TemplateEnum.WELCOME_REGISTRATION_STUDENT

    default_tpls = db.query(DefaultTemplateLetter).filter_by(ref=ref).all()
    if len(default_tpls) == 0:
        raise Exception(f"DefaultTemplateLetter with ref '{ref}' not found")

    tags_data = [
        {
            "tag": "first_name",
            "name": "Prénom",
            "description": "Prénom de l'étudiant",
        },
        {
            "tag": "last_name",
            "name": "Nom",
            "description": "Nom de l'étudiant",
        },
        {
            "tag": "email",
            "name": "Email",
            "description": "Adresse email de l'étudiant",
        },
        {
            "tag": "phone",
            "name": "Téléphone",
            "description": "Numéro de téléphone de l'étudiant",
        },
        {
            "tag": "gender",
            "name": "Genre",
            "description": "Genre de l'étudiant (Homme / Femme)",
        },
        {
            "tag": "date_envoi",
            "name": "Date d'envoi",
            "description": "Date d'envoi du message (format JJ/MM/AAAA)",
        },
        {
            "tag": "hour_envoi",
            "name": "Heure d'envoi",
            "description": "Heure d'envoi du message (format HH:MM)",
        },
    ]
    
    for default_tpl in default_tpls:
        for tag in tags_data:
            existing = db.query(TagTemplateLetter).filter_by(
                tag=tag["tag"], default_template_letter_id=default_tpl.id
            ).first()

            if existing:
                existing.name = tag["name"]
                existing.description = tag["description"]
            else:
                db.add(TagTemplateLetter(
                    **tag,
                    default_template_letter_id=default_tpl.id
                ))

    db.commit()

def seed_tags_reset_pass_student(db: Session):
    ref = TemplateEnum.RESET_PASS_STUDENT

    default_tpls = db.query(DefaultTemplateLetter).filter_by(ref=ref, template_letter_type=TemplateLetterType.EMAIL).all()
    if len(default_tpls) == 0:
        raise Exception(f"DefaultTemplateLetter with ref '{ref}' not found")

    tags_data = [
        {
            "tag": "first_name",
            "name": "Prénom",
            "description": "Prénom de l'étudiant",
        },
        {
            "tag": "last_name",
            "name": "Nom",
            "description": "Nom de l'étudiant",
        },
        {
            "tag": "email",
            "name": "Email",
            "description": "Adresse email de l'étudiant",
        },
        {
            "tag": "link",
            "name": "Lien",
            "description": "Lien personnalisé pour l'étudiant",
        },
        {
            "tag": "date_envoi",
            "name": "Date d'envoi",
            "description": "Date d'envoi du message (format JJ/MM/AAAA)",
        },
        {
            "tag": "hour_envoi",
            "name": "Heure d'envoi",
            "description": "Heure d'envoi du message (format HH:MM)",
        },
    ]
    
    for default_tpl in default_tpls:
        for tag in tags_data:
            existing = db.query(TagTemplateLetter).filter_by(
                tag=tag["tag"], default_template_letter_id=default_tpl.id
            ).first()

            if existing:
                existing.name = tag["name"]
                existing.description = tag["description"]
            else:
                db.add(TagTemplateLetter(
                    **tag,
                    default_template_letter_id=default_tpl.id
                ))

    db.commit()
    
    default_tpls = db.query(DefaultTemplateLetter).filter_by(ref=ref, template_letter_type=TemplateLetterType.SMS).all()
    if len(default_tpls) == 0:
        raise Exception(f"DefaultTemplateLetter with ref '{ref}' not found")

    tags_data = [
        {
            "tag": "first_name",
            "name": "Prénom",
            "description": "Prénom de l'étudiant",
        },
        {
            "tag": "last_name",
            "name": "Nom",
            "description": "Nom de l'étudiant",
        },
        {
            "tag": "phone",
            "name": "Téléphone",
            "description": "Numéro de téléphone de l'étudiant",
        },
        {
            "tag": "sms_code",
            "name": "code de vérification",
            "description": "code de vérification pour l'étudiant",
        },
        {
            "tag": "date_envoi",
            "name": "Date d'envoi",
            "description": "Date d'envoi du message (format JJ/MM/AAAA)",
        },
        {
            "tag": "hour_envoi",
            "name": "Heure d'envoi",
            "description": "Heure d'envoi du message (format HH:MM)",
        },
    ]
    
    for default_tpl in default_tpls:
        for tag in tags_data:
            existing = db.query(TagTemplateLetter).filter_by(
                tag=tag["tag"], default_template_letter_id=default_tpl.id
            ).first()

            if existing:
                existing.name = tag["name"]
                existing.description = tag["description"]
            else:
                db.add(TagTemplateLetter(
                    **tag,
                    default_template_letter_id=default_tpl.id
                ))

    db.commit()
    
def seed_tags_reset_success_student(db: Session):
    ref = TemplateEnum.PASS_RESET_SUCCESS_STUDENT

    default_tpls = db.query(DefaultTemplateLetter).filter_by(ref=ref, template_letter_type=TemplateLetterType.EMAIL).all()
    if len(default_tpls) == 0:
        raise Exception(f"DefaultTemplateLetter with ref '{ref}' not found")

    tags_data = [
        {
            "tag": "first_name",
            "name": "Prénom",
            "description": "Prénom de l'étudiant",
        },
        {
            "tag": "last_name",
            "name": "Nom",
            "description": "Nom de l'étudiant",
        },
        {
            "tag": "email",
            "name": "Email",
            "description": "Adresse email de l'étudiant",
        },
        {
            "tag": "date_envoi",
            "name": "Date d'envoi",
            "description": "Date d'envoi du message (format JJ/MM/AAAA)",
        },
        {
            "tag": "hour_envoi",
            "name": "Heure d'envoi",
            "description": "Heure d'envoi du message (format HH:MM)",
        },
    ]
    
    for default_tpl in default_tpls:
        for tag in tags_data:
            existing = db.query(TagTemplateLetter).filter_by(
                tag=tag["tag"], default_template_letter_id=default_tpl.id
            ).first()

            if existing:
                existing.name = tag["name"]
                existing.description = tag["description"]
            else:
                db.add(TagTemplateLetter(
                    **tag,
                    default_template_letter_id=default_tpl.id
                ))

    db.commit()
    
    default_tpls = db.query(DefaultTemplateLetter).filter_by(ref=ref, template_letter_type=TemplateLetterType.SMS).all()
    if len(default_tpls) == 0:
        raise Exception(f"DefaultTemplateLetter with ref '{ref}' not found")

    tags_data = [
        {
            "tag": "first_name",
            "name": "Prénom",
            "description": "Prénom de l'étudiant",
        },
        {
            "tag": "last_name",
            "name": "Nom",
            "description": "Nom de l'étudiant",
        },
        {
            "tag": "phone",
            "name": "Téléphone",
            "description": "Numéro de téléphone de l'étudiant",
        },
        {
            "tag": "date_envoi",
            "name": "Date d'envoi",
            "description": "Date d'envoi du message (format JJ/MM/AAAA)",
        },
        {
            "tag": "hour_envoi",
            "name": "Heure d'envoi",
            "description": "Heure d'envoi du message (format HH:MM)",
        },
    ]
    
    for default_tpl in default_tpls:
        for tag in tags_data:
            existing = db.query(TagTemplateLetter).filter_by(
                tag=tag["tag"], default_template_letter_id=default_tpl.id
            ).first()

            if existing:
                existing.name = tag["name"]
                existing.description = tag["description"]
            else:
                db.add(TagTemplateLetter(
                    **tag,
                    default_template_letter_id=default_tpl.id
                ))

    db.commit()
  

def seed_tags_request_created_school_admin(db: Session):
    ref = TemplateEnum.REQUEST_CREATED_SCHOOL_ADMIN

    # Seed pour EMAIL
    default_tpls = db.query(DefaultTemplateLetter).filter_by(
        ref=ref, template_letter_type=TemplateLetterType.EMAIL
    ).all()
    if not default_tpls:
        raise Exception(f"DefaultTemplateLetter with ref '{ref}' not found (EMAIL)")

    email_tags = [
        {
            "tag": "first_name",
            "name": "Prénom",
            "description": "Prénom de l'administrateur de l'école",
        },
        {
            "tag": "last_name",
            "name": "Nom",
            "description": "Nom de l'administrateur de l'école",
        },
        {
            "tag": "email",
            "name": "Email",
            "description": "Adresse email de l'administrateur",
        },
        {
            "tag": "phone",
            "name": "Téléphone",
            "description": "Numéro de téléphone de l'administrateur",
        },
        {
            "tag": "school_name",
            "name": "Nom de l'école",
            "description": "Nom de l'école concernée",
        },
        {
            "tag": "date_envoi",
            "name": "Date d'envoi",
            "description": "Date d'envoi du message (format JJ/MM/AAAA)",
        },
        {
            "tag": "hour_envoi",
            "name": "Heure d'envoi",
            "description": "Heure d'envoi du message (format HH:MM)",
        },
    ]
    
    for default_tpl in default_tpls:
        for tag in email_tags:
            existing = db.query(TagTemplateLetter).filter_by(
                tag=tag["tag"], default_template_letter_id=default_tpl.id
            ).first()
            if existing:
                existing.name = tag["name"]
                existing.description = tag["description"]
            else:
                db.add(TagTemplateLetter(
                    **tag,
                    default_template_letter_id=default_tpl.id
                ))
    db.commit()

    # Seed pour SMS
    default_tpls = db.query(DefaultTemplateLetter).filter_by(
        ref=ref, template_letter_type=TemplateLetterType.SMS
    ).all()
    if not default_tpls:
        raise Exception(f"DefaultTemplateLetter with ref '{ref}' not found (SMS)")

    sms_tags = [
        {
            "tag": "first_name",
            "name": "Prénom",
            "description": "Prénom de l'administrateur",
        },
        {
            "tag": "sms_code",
            "name": "Code de vérification",
            "description": "Code de vérification pour l'administrateur",
        },
        {
            "tag": "date_envoi",
            "name": "Date d'envoi",
            "description": "Date d'envoi du message (format JJ/MM/AAAA)",
        },
        {
            "tag": "hour_envoi",
            "name": "Heure d'envoi",
            "description": "Heure d'envoi du message (format HH:MM)",
        },
    ]
    
    for default_tpl in default_tpls:
        for tag in sms_tags:
            existing = db.query(TagTemplateLetter).filter_by(
                tag=tag["tag"], default_template_letter_id=default_tpl.id
            ).first()
            if existing:
                existing.name = tag["name"]
                existing.description = tag["description"]
            else:
                db.add(TagTemplateLetter(
                    **tag,
                    default_template_letter_id=default_tpl.id
                ))
    db.commit()

def seed_tags_reset_pass_school_admin(db: Session):
    ref = TemplateEnum.RESET_PASS_SCHOOL_ADMIN

    # Seed pour EMAIL
    default_tpls = db.query(DefaultTemplateLetter).filter_by(
        ref=ref, template_letter_type=TemplateLetterType.EMAIL
    ).all()
    if not default_tpls:
        raise Exception(f"DefaultTemplateLetter with ref '{ref}' not found (EMAIL)")

    email_tags = [
        {
            "tag": "first_name",
            "name": "Prénom",
            "description": "Prénom de l'administrateur de l'école",
        },
        {
            "tag": "last_name",
            "name": "Nom",
            "description": "Nom de l'administrateur de l'école",
        },
        {
            "tag": "email",
            "name": "Email",
            "description": "Adresse email de l'administrateur",
        },
        {
            "tag": "link",
            "name": "Lien",
            "description": "Lien personnalisé pour réinitialiser le mot de passe",
        },
        {
            "tag": "date_envoi",
            "name": "Date d'envoi",
            "description": "Date d'envoi (format JJ/MM/AAAA)",
        },
        {
            "tag": "hour_envoi",
            "name": "Heure d'envoi",
            "description": "Heure d'envoi (format HH:MM)",
        },
    ]
    
    for default_tpl in default_tpls:
        for tag in email_tags:
            existing = db.query(TagTemplateLetter).filter_by(
                tag=tag["tag"], default_template_letter_id=default_tpl.id
            ).first()
            if existing:
                existing.name = tag["name"]
                existing.description = tag["description"]
            else:
                db.add(TagTemplateLetter(
                    **tag,
                    default_template_letter_id=default_tpl.id
                ))
    db.commit()

    # Seed pour SMS
    default_tpls = db.query(DefaultTemplateLetter).filter_by(
        ref=ref, template_letter_type=TemplateLetterType.SMS
    ).all()
    if not default_tpls:
        raise Exception(f"DefaultTemplateLetter with ref '{ref}' not found (SMS)")

    sms_tags = [
        {
            "tag": "first_name",
            "name": "Prénom",
            "description": "Prénom de l'administrateur",
        },
        {
            "tag": "last_name",
            "name": "Nom",
            "description": "Nom de l'administrateur",
        },
        {
            "tag": "sms_code",
            "name": "Code de vérification",
            "description": "Code de vérification pour réinitialiser le mot de passe",
        },
        {
            "tag": "date_envoi",
            "name": "Date d'envoi",
            "description": "Date d'envoi (format JJ/MM/AAAA)",
        },
        {
            "tag": "hour_envoi",
            "name": "Heure d'envoi",
            "description": "Heure d'envoi (format HH:MM)",
        },
    ]
    
    for default_tpl in default_tpls:
        for tag in sms_tags:
            existing = db.query(TagTemplateLetter).filter_by(
                tag=tag["tag"], default_template_letter_id=default_tpl.id
            ).first()
            if existing:
                existing.name = tag["name"]
                existing.description = tag["description"]
            else:
                db.add(TagTemplateLetter(
                    **tag,
                    default_template_letter_id=default_tpl.id
                ))
    db.commit()

def seed_tags_welcome_registration_school_admin(db: Session):
    ref = TemplateEnum.WELCOME_REGISTRATION_SCHOOL_ADMIN

    # Ici, on peut se contenter d'une seule version (EMAIL par exemple) si SMS n'est pas nécessaire
    default_tpls = db.query(DefaultTemplateLetter).filter_by(ref=ref).all()
    if not default_tpls:
        raise Exception(f"DefaultTemplateLetter with ref '{ref}' not found")

    tags_data = [
        {
            "tag": "first_name",
            "name": "Prénom",
            "description": "Prénom de l'administrateur de l'école",
        },
        {
            "tag": "last_name",
            "name": "Nom",
            "description": "Nom de l'administrateur de l'école",
        },
        {
            "tag": "email",
            "name": "Email",
            "description": "Adresse email de l'administrateur",
        },
        {
            "tag": "phone",
            "name": "Téléphone",
            "description": "Numéro de téléphone de l'administrateur",
        },
        {
            "tag": "date_envoi",
            "name": "Date d'envoi",
            "description": "Date d'envoi du message (format JJ/MM/AAAA)",
        },
        {
            "tag": "hour_envoi",
            "name": "Heure d'envoi",
            "description": "Heure d'envoi du message (format HH:MM)",
        },
    ]
    
    for default_tpl in default_tpls:
        for tag in tags_data:
            existing = db.query(TagTemplateLetter).filter_by(
                tag=tag["tag"], default_template_letter_id=default_tpl.id
            ).first()
            if existing:
                existing.name = tag["name"]
                existing.description = tag["description"]
            else:
                db.add(TagTemplateLetter(
                    **tag,
                    default_template_letter_id=default_tpl.id
                ))
    db.commit()

def seed_tags_account_access_school_admin(db: Session):
    ref = TemplateEnum.ACCOUNT_ACCESS_SCHOOL_ADMIN

    # Pour ce template, supposons qu'on dispose d'une version EMAIL et SMS
    default_tpls = db.query(DefaultTemplateLetter).filter_by(
        ref=ref, template_letter_type=TemplateLetterType.EMAIL
    ).all()
    if not default_tpls:
        raise Exception(f"DefaultTemplateLetter with ref '{ref}' not found (EMAIL)")

    email_tags = [
        {
            "tag": "first_name",
            "name": "Prénom",
            "description": "Prénom de l'administrateur",
        },
        {
            "tag": "last_name",
            "name": "Nom",
            "description": "Nom de l'administrateur",
        },
        {
            "tag": "email",
            "name": "Email",
            "description": "Email de l'administrateur",
        },
        {
            "tag": "account_link",
            "name": "Lien d'accès",
            "description": "Lien pour accéder au compte administrateur",
        },
        {
            "tag": "date_envoi",
            "name": "Date d'envoi",
            "description": "Date d'envoi du message (format JJ/MM/AAAA)",
        },
        {
            "tag": "hour_envoi",
            "name": "Heure d'envoi",
            "description": "Heure d'envoi du message (format HH:MM)",
        },
    ]
    
    for default_tpl in default_tpls:
        for tag in email_tags:
            existing = db.query(TagTemplateLetter).filter_by(
                tag=tag["tag"], default_template_letter_id=default_tpl.id
            ).first()
            if existing:
                existing.name = tag["name"]
                existing.description = tag["description"]
            else:
                db.add(TagTemplateLetter(
                    **tag,
                    default_template_letter_id=default_tpl.id
                ))
    db.commit()

    # Version SMS
    default_tpls = db.query(DefaultTemplateLetter).filter_by(
        ref=ref, template_letter_type=TemplateLetterType.SMS
    ).all()
    if not default_tpls:
        raise Exception(f"DefaultTemplateLetter with ref '{ref}' not found (SMS)")

    sms_tags = [
        {
            "tag": "first_name",
            "name": "Prénom",
            "description": "Prénom de l'administrateur",
        },
        {
            "tag": "sms_code",
            "name": "Code d'accès",
            "description": "Code ou lien court pour l'accès au compte",
        },
        {
            "tag": "date_envoi",
            "name": "Date d'envoi",
            "description": "Date d'envoi (format JJ/MM/AAAA)",
        },
        {
            "tag": "hour_envoi",
            "name": "Heure d'envoi",
            "description": "Heure d'envoi (format HH:MM)",
        },
    ]
    
    for default_tpl in default_tpls:
        for tag in sms_tags:
            existing = db.query(TagTemplateLetter).filter_by(
                tag=tag["tag"], default_template_letter_id=default_tpl.id
            ).first()
            if existing:
                existing.name = tag["name"]
                existing.description = tag["description"]
            else:
                db.add(TagTemplateLetter(
                    **tag,
                    default_template_letter_id=default_tpl.id
                ))
    db.commit()

def seed_tags_reject_document_student(db: Session):
    ref = TemplateEnum.REJECT_DOCUMENT_STUDENT
    default_tpls = db.query(DefaultTemplateLetter).filter_by(
        ref=ref, template_letter_type=TemplateLetterType.EMAIL
    ).all()
    if not default_tpls:
        raise Exception(f"DefaultTemplateLetter with ref '{ref}' not found (EMAIL)")
        
    email_tags = [
        {
            "tag": "first_name",
            "name": "Prénom",
            "description": "Prénom de l'administrateur",
        },
        {
            "tag": "last_name",
            "name": "Nom",
            "description": "Nom de l'administrateur",
        },
        {
            "tag": "document_name",
            "name": "Nom du document",
            "description": "Nom du document rejeté",
        },
        {
            "tag": "reason",
            "name": "Motif du rejet",
            "description": "Motif du rejet du document",
        },
        {
            "tag": "date_envoi",
            "name": "Date d'envoi",
            "description": "Date d'envoi du message (format JJ/MM/AAAA)",
        },
        {
            "tag": "hour_envoi",
            "name": "Heure d'envoi",
            "description": "Heure d'envoi du message (format HH:MM)",
        },
    ]
    
    for default_tpl in default_tpls:
        for tag in email_tags:
            existing = db.query(TagTemplateLetter).filter_by(
                tag=tag["tag"], default_template_letter_id=default_tpl.id
            ).first()
            if existing:
                existing.name = tag["name"]
                existing.description = tag["description"]
            else:
                db.add(TagTemplateLetter(
                    **tag,
                    default_template_letter_id=default_tpl.id
                ))
    db.commit()
    
def seed_tags_accept_document_student(db: Session):
    ref = TemplateEnum.ACCEPT_DOCUMENT_STUDENT
    default_tpls = db.query(DefaultTemplateLetter).filter_by(
        ref=ref, template_letter_type=TemplateLetterType.EMAIL
    ).all()
    if not default_tpls:
        raise Exception(f"DefaultTemplateLetter with ref '{ref}' not found (EMAIL)")
        
    email_tags = [
        {
            "tag": "first_name",
            "name": "Prénom",
            "description": "Prénom de l'administrateur",
        },
        {
            "tag": "last_name",
            "name": "Nom",
            "description": "Nom de l'administrateur",
        },
        {
            "tag": "document_name",
            "name": "Nom du document",
            "description": "Nom du document accepté",
        },
        {
            "tag": "date_envoi",
            "name": "Date d'envoi",
            "description": "Date d'envoi du message (format JJ/MM/AAAA)",
        },
        {
            "tag": "hour_envoi",
            "name": "Heure d'envoi",
            "description": "Heure d'envoi du message (format HH:MM)",
        },
    ]
    
    for default_tpl in default_tpls:
        for tag in email_tags:
            existing = db.query(TagTemplateLetter).filter_by(
                tag=tag["tag"], default_template_letter_id=default_tpl.id
            ).first()
            if existing:
                existing.name = tag["name"]
                existing.description = tag["description"]
            else:
                db.add(TagTemplateLetter(
                    **tag,
                    default_template_letter_id=default_tpl.id
                ))
    db.commit()
from sqlalchemy.orm import Session
from app.models.v1.default_template_letter import DefaultTemplateLetter
from app.utils.enums.template_enum import TemplateEnum
from app.models.v1.template_letter import TemplateLetterType

def seed_default_template_letters(db: Session):
    templates_data = [
        # Templates EMAIL pour étudiant et admin école
        {
            "ref": TemplateEnum.CONFIRMATION_REGISTRATION_STUDENT,
            "name": "Confirmation d’inscription - Étudiant",
            "description": "Envoyé après la soumission du formulaire d'inscription étudiant.",
            "template_letter_type": TemplateLetterType.EMAIL,
            "template_letter_id": None
        },
        {
            "ref": TemplateEnum.WELCOME_REGISTRATION_STUDENT,
            "name": "Bienvenue - Étudiant",
            "description": "Bienvenue envoyée après la validation du compte étudiant.",
            "template_letter_type": TemplateLetterType.EMAIL,
            "template_letter_id": None
        },
        {
            "ref": TemplateEnum.RESET_PASS_STUDENT,
            "name": "Réinitialisation de mot de passe - Étudiant",
            "description": "Instructions de réinitialisation de mot de passe pour un étudiant.",
            "template_letter_type": TemplateLetterType.EMAIL,
            "template_letter_id": None
        },
        {
            "ref": TemplateEnum.PASS_RESET_SUCCESS_STUDENT,
            "name": "Mot de passe réinitialisé - Étudiant",
            "description": "Notification après réinitialisation réussie du mot de passe.",
            "template_letter_type": TemplateLetterType.EMAIL,
            "template_letter_id": None
        },
        {
            "ref": TemplateEnum.REQUEST_CREATED_SCHOOL_ADMIN,
            "name": "Demande créée - Admin École",
            "description": "Confirmation de réception d'une demande d'enregistrement admin école.",
            "template_letter_type": TemplateLetterType.EMAIL,
            "template_letter_id": None
        },
        {
            "ref": TemplateEnum.RESET_PASS_SCHOOL_ADMIN,
            "name": "Réinitialisation de mot de passe - Admin École",
            "description": "Instructions de réinitialisation pour un compte admin école.",
            "template_letter_type": TemplateLetterType.EMAIL,
            "template_letter_id": None
        },
        {
            "ref": TemplateEnum.WELCOME_REGISTRATION_SCHOOL_ADMIN,
            "name": "Bienvenue - Admin École",
            "description": "Message de bienvenue pour les nouveaux administrateurs école.",
            "template_letter_type": TemplateLetterType.EMAIL,
            "template_letter_id": None
        },
        {
            "ref": TemplateEnum.ACCOUNT_ACCESS_SCHOOL_ADMIN,
            "name": "Accès au compte - Admin École",
            "description": "Détails d’accès au compte pour l’administrateur de l’école.",
            "template_letter_type": TemplateLetterType.EMAIL,
            "template_letter_id": None
        },
        {
            "ref": TemplateEnum.REJECT_DOCUMENT_STUDENT,
            "name": "Rejet de document - Étudiant",
            "description": "Notification de rejet de document pour un étudiant.",
            "template_letter_type": TemplateLetterType.EMAIL,
            "template_letter_id": None
        },
        {
            "ref": TemplateEnum.ACCEPT_DOCUMENT_STUDENT,
            "name": "Acceptation de document - Étudiant",
            "description": "Notification d’acceptation de document pour un étudiant.",
            "template_letter_type": TemplateLetterType.EMAIL,
            "template_letter_id": None
        },

        # Templates SMS pour étudiant et admin école
        {
            "ref": TemplateEnum.CONFIRMATION_REGISTRATION_STUDENT,
            "name": "Confirmation d’inscription par SMS - Étudiant",
            "description": "SMS envoyé après la soumission du formulaire d'inscription étudiant.",
            "template_letter_type": TemplateLetterType.SMS,
            "template_letter_id": None
        },
        {
            "ref": TemplateEnum.WELCOME_REGISTRATION_STUDENT,
            "name": "Bienvenue par SMS - Étudiant",
            "description": "SMS de bienvenue après la validation du compte étudiant.",
            "template_letter_type": TemplateLetterType.SMS,
            "template_letter_id": None
        },
        {
            "ref": TemplateEnum.RESET_PASS_STUDENT,
            "name": "Réinitialisation de mot de passe par SMS - Étudiant",
            "description": "Instructions de réinitialisation de mot de passe envoyées par SMS pour un étudiant.",
            "template_letter_type": TemplateLetterType.SMS,
            "template_letter_id": None
        },
        {
            "ref": TemplateEnum.PASS_RESET_SUCCESS_STUDENT,
            "name": "Mot de passe réinitialisé par SMS - Étudiant",
            "description": "Notification SMS après réinitialisation réussie du mot de passe.",
            "template_letter_type": TemplateLetterType.SMS,
            "template_letter_id": None
        },
        {
            "ref": TemplateEnum.REQUEST_CREATED_SCHOOL_ADMIN,
            "name": "Demande créée par SMS - Admin École",
            "description": "SMS de confirmation pour la réception d'une demande d'enregistrement admin école.",
            "template_letter_type": TemplateLetterType.SMS,
            "template_letter_id": None
        },
        {
            "ref": TemplateEnum.RESET_PASS_SCHOOL_ADMIN,
            "name": "Réinitialisation de mot de passe par SMS - Admin École",
            "description": "Instructions de réinitialisation envoyées par SMS pour un compte admin école.",
            "template_letter_type": TemplateLetterType.SMS,
            "template_letter_id": None
        },
        {
            "ref": TemplateEnum.WELCOME_REGISTRATION_SCHOOL_ADMIN,
            "name": "Bienvenue par SMS - Admin École",
            "description": "Message de bienvenue par SMS pour les nouveaux administrateurs école.",
            "template_letter_type": TemplateLetterType.SMS,
            "template_letter_id": None
        },
        {
            "ref": TemplateEnum.ACCOUNT_ACCESS_SCHOOL_ADMIN,
            "name": "Accès au compte par SMS - Admin École",
            "description": "Détails d’accès envoyés par SMS pour l’administrateur de l’école.",
            "template_letter_type": TemplateLetterType.SMS,
            "template_letter_id": None
        }
    ]

    for tpl in templates_data:
        existing = db.query(DefaultTemplateLetter).filter_by(ref=tpl["ref"], template_letter_type=tpl["template_letter_type"]).first()
        if existing:
            for key, value in tpl.items():
                setattr(existing, key, value)
        else:
            db.add(DefaultTemplateLetter(**tpl))

    db.commit()

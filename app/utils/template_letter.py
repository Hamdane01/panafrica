from sqlalchemy.orm import Session
from app.models.v1.template_letter import TemplateLetterType
from app.utils.enums.template_enum import TemplateEnum
from app.models.v1.default_template_letter import DefaultTemplateLetter as DefaultTemplateLetterModel
from app.models.v1.template_letter import TemplateLetter as TemplateLetterModel
from datetime import datetime
from bs4 import BeautifulSoup

class TemplateLetterUtil:
    
    @staticmethod
    def convert_html_to_text(html_content):
        if not html_content:
            return ""
    
        soup = BeautifulSoup(html_content, 'lxml')
        text = soup.get_text(separator='\n', strip=True)
        
        return text
    
    @staticmethod
    def remplacer_tags(text: str, replacements: dict) -> str:
        """
        Remplace les occurrences de clés entre doubles accolades dans le texte par leurs valeurs associées,
        et ajoute les informations d'envoi (date et heure) s'ils ne sont pas présents.

        Args:
            text (str): Le texte dans lequel effectuer les remplacements. 
                        Ex. "Bonjour {{first_name}} {{last_name}}, envoyé le {{date_envoi}} à {{hour_envoi}}."
            replacements (dict): Un dictionnaire contenant les paires clé:valeur. 
                                Par exemple: { 'first_name': 'khalid', 'last_name': 'sahih', 'sms_code': '125485' }.

        Returns:
            str: Le texte modifié avec les remplacements effectués.
        """
        # Récupère l'heure et la date courantes
        now = datetime.now()
        # Format de la date en JJ/MM/AAAA
        if "date_envoi" not in replacements:
            replacements["date_envoi"] = now.strftime("%d/%m/%Y")
        # Format de l'heure en HH:MM
        if "hour_envoi" not in replacements:
            replacements["hour_envoi"] = now.strftime("%H:%M")
            
        # Parcours le dictionnaire pour remplacer les placeholders dans le texte
        for key, value in replacements.items():
            token = f"{{{{{key}}}}}"  # Construit la chaîne "{{key}}"
            text = text.replace(token, str(value))
            
        return text


    @staticmethod
    def find_letter_from_db(db: Session, ref: TemplateEnum, template_letter_type: TemplateLetterType) -> TemplateLetterModel:
        default_tpl = db.query(DefaultTemplateLetterModel).filter_by(ref=ref, template_letter_type=template_letter_type).first()
        if default_tpl and default_tpl.template_letter:
            return default_tpl.template_letter
        return None

    @staticmethod
    def get_letter(db: Session, ref: TemplateEnum, template_letter_type: TemplateLetterType, replacements: dict) -> str:
        subject = None
        content = None
        template_letter = TemplateLetterUtil.find_letter_from_db(db, ref, template_letter_type)
        if template_letter:
            subject = TemplateLetterUtil.remplacer_tags(template_letter.subject, replacements)
            content = TemplateLetterUtil.remplacer_tags(template_letter.content, replacements)
            
        return (subject, content) #TemplateLetterUtil.convert_html_to_text(content) if content else None)


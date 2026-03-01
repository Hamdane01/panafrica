from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.v1.default_template_letter import DefaultTemplateLetter as DefaultTemplateLetterModel, TemplateEnum
from app.models.v1.template_letter import TemplateLetterType
from app.schemas.v1.default_template_letter import DefaultTemplateLetterInput, DefaultTemplateLetterOutput

class DefaultTemplateLetterService:
    @staticmethod
    def create_default_template(db: Session, data: DefaultTemplateLetterInput) -> DefaultTemplateLetterModel:
        """
        Crée une nouvelle entrée de default template letter.
        """
        try:
            # Vérifier si une entrée avec cet identifiant (TemplateEnum) existe déjà
            existing = db.query(DefaultTemplateLetterModel).filter(
                DefaultTemplateLetterModel.id == data.id
            ).first()
            if existing:
                raise HTTPException(status_code=400, detail="Default template already exists for this type.")
            
            default_template = DefaultTemplateLetterModel(
                id=data.id,
                ref=data.ref,
                template_letter_id=data.template_letter_id,
                template_letter_type=data.template_letter_type,
                name=data.name,
                description=data.description
            )
            db.add(default_template)
            db.commit()
            db.refresh(default_template)
            return default_template
        
        except HTTPException as e:
            db.rollback()
            raise e
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(e))
    
    @staticmethod
    def get_default_templates(db: Session, skip: int = 0, limit: int = 100) -> list[DefaultTemplateLetterModel]:
        """
        Récupère la liste paginée des default template letters.
        """
        try:
            default_templates = db.query(DefaultTemplateLetterModel).offset(skip).limit(limit).all()
            return default_templates
        
        except HTTPException as e:
            raise e
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @staticmethod
    def get_default_template(db: Session, red: TemplateEnum) -> DefaultTemplateLetterModel:
        """
        Récupère un default template letter selon son identifiant.
        """
        try:
            default_template = db.query(DefaultTemplateLetterModel).filter(
                DefaultTemplateLetterModel.ref == red
            ).first()
            if not default_template:
                raise HTTPException(status_code=404, detail="Default template not found")
            return default_template
        
        except HTTPException as e:
            raise e
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
        
    @staticmethod
    def get_default_template_by_id(db: Session, id: int) -> DefaultTemplateLetterModel:
        """
        Récupère un default template letter selon son identifiant.
        """
        try:
            default_template = db.query(DefaultTemplateLetterModel).filter(
                DefaultTemplateLetterModel.id == id
            ).first()
            if not default_template:
                raise HTTPException(status_code=404, detail="Default template not found")
            return default_template
        
        except HTTPException as e:
            raise e
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
        
    @staticmethod
    def get_default_template_by_type(db: Session, template_enum: TemplateEnum, template_letter_type: TemplateLetterType) -> DefaultTemplateLetterModel:
        """
        Récupère un default template letter selon son type et le type de template letter.
        """
        try:
            default_template = db.query(DefaultTemplateLetterModel).filter(
                DefaultTemplateLetterModel.id == template_enum,
                DefaultTemplateLetterModel.template_letter_type == template_letter_type
            ).first()
            if not default_template:
                raise HTTPException(status_code=404, detail="Default template not found")
            return default_template
        except HTTPException as e:
            raise e
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @staticmethod
    def update_default_template(db: Session, id: int, template_letter_id: int) -> DefaultTemplateLetterModel:
        """
        Met à jour un default template letter existant.
        """
        try:
            default_template = db.query(DefaultTemplateLetterModel).filter(
                DefaultTemplateLetterModel.id == id
            ).first()
            if not default_template:
                raise HTTPException(status_code=404, detail="Default template not found")
            
            # Mise à jour des champs (l'id ne se modifie pas car il s'agit de l'identifiant unique)
            default_template.template_letter_id = None if template_letter_id == 0 else template_letter_id
            
            db.commit()
            db.refresh(default_template)
            return default_template
        except HTTPException as e:
            db.rollback()
            raise e
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(e))
    
    @staticmethod
    def delete_default_template(db: Session, default_template_id: TemplateEnum) -> bool:
        """
        Supprime un default template letter selon son identifiant.
        """
        try:
            default_template = db.query(DefaultTemplateLetterModel).filter(
                DefaultTemplateLetterModel.id == default_template_id
            ).first()
            if not default_template:
                raise HTTPException(status_code=404, detail="Default template not found")
            
            db.delete(default_template)
            db.commit()
            return True
        except HTTPException as e:
            db.rollback()
            raise e
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(e))

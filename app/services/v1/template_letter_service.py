from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.v1.template_letter import TemplateLetter as TemplateLetterModel, TemplateLetterType
from app.schemas.v1 import template_letter as template_letter_schemas

class TemplateLetterService:
    
    @staticmethod
    def create_template(db: Session, template_data: template_letter_schemas.TemplateLetterInput) -> TemplateLetterModel:
        """
        Crée un nouveau template letter.
        """
        try:
            db_template = TemplateLetterModel(
                name=template_data.name,
                subject=template_data.subject,
                content=template_data.content,
                is_active=template_data.is_active,
                template_letter_type=template_data.template_letter_type,
                default_template_letter_id=template_data.default_template_letter_id
            )
            db.add(db_template)
            db.commit()
            db.refresh(db_template)
            return db_template
        except HTTPException as e:
            db.rollback()
            raise e
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(e))
    
    @staticmethod
    def get_templates(
        db: Session,
        search: str = None,
        skip: int = 0,
        limit: int = 100,
        template_letter_type: TemplateLetterType = None
    ) -> dict:
        """
        Récupère une liste paginée de templates ainsi que le nombre total d'enregistrements.
        La recherche est effectuée sur le nom du template.
        
        Retourne un dictionnaire avec :
        - templates: la liste des templates paginée
        - totalCount: le nombre total d'enregistrements correspondant aux critères
        """
        try:
            # Construire la requête de base
            query = db.query(TemplateLetterModel)
            if search:
                query = query.filter(TemplateLetterModel.name.ilike(f"%{search}%"))
            if template_letter_type:
                query = query.filter(TemplateLetterModel.template_letter_type == template_letter_type)
            
            # Calculer le nombre total avant pagination
            total = query.order_by(None).count()
            
            # Appliquer la pagination et récupérer les résultats
            templates = query.offset(skip).limit(limit).all()
            
            return {"templates": templates, "totalCount": total}
        except HTTPException as e:
            raise e
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @staticmethod
    def get_template(db: Session, template_id: int) -> TemplateLetterModel:
        """
        Récupère un template en fonction de son ID.
        """
        try:
            template = db.query(TemplateLetterModel).filter(TemplateLetterModel.id == template_id).first()
            if not template:
                raise HTTPException(status_code=404, detail="Template not found")
            return template
        
        except HTTPException as e:
            raise e
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    @staticmethod
    def update_template(db: Session, template_id: int, template_data: template_letter_schemas.TemplateLetterInput) -> TemplateLetterModel:
        """
        Met à jour un template existant.
        """
        try:
            template = db.query(TemplateLetterModel).filter(TemplateLetterModel.id == template_id).first()
            if not template:
                raise HTTPException(status_code=404, detail="Template not found")
            
            template.name = template_data.name
            template.subject = template_data.subject
            template.content = template_data.content
            template.is_active = template_data.is_active
            template.template_letter_type = template_data.template_letter_type
            template.default_template_letter_id = template_data.default_template_letter_id
            
            db.commit()
            db.refresh(template)
            return template
        
        except HTTPException as e:
            db.rollback()
            raise e
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(e))
    
    @staticmethod
    def delete_template(db: Session, template_id: int) -> bool:
        """
        Supprime un template en fonction de son ID.
        """
        try:
            template = db.query(TemplateLetterModel).filter(TemplateLetterModel.id == template_id).first()
            if not template:
                raise HTTPException(status_code=404, detail="Template not found")
            db.delete(template)
            db.commit()
            return True
        except HTTPException as e:
            db.rollback()
            raise e
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(e))
    
    @staticmethod
    def activate_template(db: Session, template_id: int) -> TemplateLetterModel:
        """
        Active un template en définissant is_active à True.
        """
        try:
            template = db.query(TemplateLetterModel).filter(TemplateLetterModel.id == template_id).first()
            if not template:
                raise HTTPException(status_code=404, detail="Template not found")
            template.is_active = True
            db.commit()
            db.refresh(template)
            return template
        except HTTPException as e:
            db.rollback()
            raise e
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(e))
    
    @staticmethod
    def deactivate_template(db: Session, template_id: int) -> TemplateLetterModel:
        """
        Désactive un template en définissant is_active à False.
        """
        try:
            template = db.query(TemplateLetterModel).filter(TemplateLetterModel.id == template_id).first()
            if not template:
                raise HTTPException(status_code=404, detail="Template not found")
            template.is_active = False
            db.commit()
            db.refresh(template)
            return template
        
        except HTTPException as e:
            db.rollback()
            raise e
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(e))
    
    @staticmethod
    def get_active_templates(db: Session, skip: int = 0, limit: int = 100) -> list[TemplateLetterModel]:
        """
        Récupère une liste paginée de templates actifs (is_active == True).
        """
        try:
            templates = db.query(TemplateLetterModel).filter(TemplateLetterModel.is_active == True).offset(skip).limit(limit).all()
            return templates
        except HTTPException as e:
            raise e
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))

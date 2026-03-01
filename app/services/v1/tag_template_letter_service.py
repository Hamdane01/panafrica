from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.v1.tag_template_letter import TagTemplateLetter
from app.schemas.v1.tag_template_letter import TagTemplateLetterInput


class TagTemplateLetterService:

    @staticmethod
    def create(db: Session, data: TagTemplateLetterInput) -> TagTemplateLetter:
        try:
            tag = TagTemplateLetter(
                tag=data.tag,
                name=data.name,
                description=data.description,
                default_template_letter_id=data.default_template_letter_id
            )
            db.add(tag)
            db.commit()
            db.refresh(tag)
            return tag
        except HTTPException as e:
            db.rollback()
            raise e
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(e))

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100) -> list[TagTemplateLetter]:
        try:
            return db.query(TagTemplateLetter).offset(skip).limit(limit).all()
        except HTTPException as e:
            raise e
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))

    @staticmethod
    def get_by_id(db: Session, tag_id: int) -> TagTemplateLetter:
        tag = db.query(TagTemplateLetter).filter(TagTemplateLetter.id == tag_id).first()
        if not tag:
            raise HTTPException(status_code=404, detail="Tag non trouvé")
        return tag

    @staticmethod
    def get_by_default_template_letter_id(db: Session, template_id: int) -> list[TagTemplateLetter]:
        return db.query(TagTemplateLetter).filter(
            TagTemplateLetter.default_template_letter_id == template_id
        ).all()

    @staticmethod
    def update(db: Session, tag_id: int, data: TagTemplateLetterInput) -> TagTemplateLetter:
        tag = db.query(TagTemplateLetter).filter(TagTemplateLetter.id == tag_id).first()
        if not tag:
            raise HTTPException(status_code=404, detail="Tag non trouvé")

        tag.tag = data.tag
        tag.name = data.name
        tag.description = data.description
        tag.default_template_letter_id = data.default_template_letter_id

        try:
            db.commit()
            db.refresh(tag)
            return tag
        except HTTPException as e:
            db.rollback()
            raise e
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(e))

    @staticmethod
    def delete(db: Session, tag_id: int) -> bool:
        tag = db.query(TagTemplateLetter).filter(TagTemplateLetter.id == tag_id).first()
        if not tag:
            raise HTTPException(status_code=404, detail="Tag non trouvé")
        try:
            db.delete(tag)
            db.commit()
            return True
        except HTTPException as e:
            db.rollback()
            raise e
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(e))

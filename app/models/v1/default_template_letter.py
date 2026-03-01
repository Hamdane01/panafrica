from sqlalchemy import Column, Enum, String, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import relationship
from app.utils.database import Base
from app.models.v1.template_letter import TemplateLetterType
from app.utils.enums.template_enum import TemplateEnum


class DefaultTemplateLetter(Base):
    __tablename__ = "default_template_letters"

    id = Column(Integer, primary_key=True, index=True)
    ref = Column(Enum(TemplateEnum), nullable=False)
    template_letter_type = Column(Enum(TemplateLetterType), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(String(255), nullable=False)

    template_letter_id = Column(Integer, ForeignKey("template_letters.id"), nullable=True)
    template_letter = relationship("TemplateLetter", foreign_keys=[template_letter_id])

    template_letters = relationship(
        "TemplateLetter",
        back_populates="default_template_letter",
        cascade="all, delete-orphan",
        foreign_keys="TemplateLetter.default_template_letter_id"
    )

    tag_template_letters = relationship(
        "TagTemplateLetter",
        back_populates="default_template_letter",
        cascade="all, delete-orphan"
    )
    
    __table_args__ = (
        # Création d'une contrainte d'unicité sur la combinaison de ref et template_letter_type
        UniqueConstraint('ref', 'template_letter_type', name='uq_default_template_letter_ref_type'),
    )

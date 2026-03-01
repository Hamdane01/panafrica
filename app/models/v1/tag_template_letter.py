#app/models/v1/tag_template_letter.py
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.utils.database import Base
from app.utils.enums.template_enum import TemplateEnum

class TagTemplateLetter(Base):
    __tablename__ = "tag_template_letters"

    id = Column(Integer, primary_key=True, index=True)
    tag = Column(String(255), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(String(255), nullable=True)

    default_template_letter_id = Column(Integer, ForeignKey("default_template_letters.id"), nullable=True)
    default_template_letter = relationship("DefaultTemplateLetter", back_populates="tag_template_letters")

    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

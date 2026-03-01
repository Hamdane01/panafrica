import enum
from sqlalchemy import Column, ForeignKey, Integer, String, Boolean, DateTime, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.utils.database import Base

class TemplateLetterType(enum.Enum):
    SMS = "sms"
    EMAIL = "email"
    
 
class TemplateLetter(Base):
    __tablename__ = "template_letters"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    subject = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    is_active = Column(Boolean, default=True)
    template_letter_type = Column(Enum(TemplateLetterType), nullable=False)

    default_template_letter_id = Column(Integer, ForeignKey("default_template_letters.id"))
    default_template_letter = relationship("DefaultTemplateLetter", back_populates="template_letters", foreign_keys=[default_template_letter_id])

    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

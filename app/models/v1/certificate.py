from sqlalchemy import Column, Integer, String, Date, Text,DateTime
from app.utils.database import Base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

class Certificate(Base):
    __tablename__ = "certificates"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, doc="Title or heading of the certificate.")
    body = Column(Text, nullable=False, doc="Main content of the certificate.")
    issue_date = Column(Date, doc="The date the certificate was issued.")
    footer = Column(String, nullable=True, doc="Footer text at the bottom of the certificate.")
    short_name = Column(String, nullable=True, doc="Short name of the certificate.")

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    student_certificates = relationship("StudentCertificate", back_populates="certificate")

from sqlalchemy import Column, Integer, String, Float, Enum as SqlEnum, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.utils.database import Base
from enum import Enum
from app.models.v1.fee import Fee

class PaymentMethod(Enum):
    cash = "Cash"
    cheque = "Cheque"
    bank_transfer = "Bank transfer"
    credit_card = "Credit card"
    online = "Online"

class PaymentStatus(Enum):
    pending = "Pending"
    succeeded = "Successed"
    failed = "Failed"
    cancelled = "Cancelled"
    
class OnlineProvider(Enum):
    stripe = "Stripe"

class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=True)  # Foreign key to link student
    fee_id = Column(Integer, ForeignKey("fees.id"), nullable=False)  # Foreign key to link fee
    amount = Column(Float, nullable=False)
    currency = Column(String, default="usd")
    description = Column(String, nullable=True)
    payment_method = Column(SqlEnum(PaymentMethod), nullable=False)
    date = Column(DateTime, default=func.now(), nullable=False)
    receipt_number = Column(String, nullable=False)

    # Common fields for all payment types
    reference_number = Column(String, nullable=True)  # Can store cheque number, transfer ref, or transaction ID

    # Fields specific to cheque payments
    cheque_number = Column(String, nullable=True)
    bank_name = Column(String, nullable=True)

    # Fields specific to credit card payments
    #card_last4 = Column(String, nullable=True)  # Only store last 4 digits for security

    # Fields specific to online payments
    provider = Column(SqlEnum(OnlineProvider), nullable=True)  # For providers like PayPal, Stripe, Square
    session_id = Column(String, nullable=True)
    

    status = Column(SqlEnum(PaymentStatus), nullable=False)  # e.g., "pending", "completed", "failed"
    
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=True) #Foreign key to link user create this payment
    cancelled_by_id = Column(Integer, ForeignKey("users.id"), nullable=True) #Foreign key to link studentuser cancel this payment
    
    cancelled_reason = Column(String, nullable=True)
    
    # Relationships
    student = relationship("Student", back_populates="payments")
    fee = relationship("Fee", back_populates="payments")
    
    created_by = relationship("User", back_populates="payments_created", foreign_keys=[created_by_id])
    cancelled_by = relationship("User", back_populates="payments_cancelled", foreign_keys=[cancelled_by_id])

    # Timestamps for record creation and updates
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

"""
Payment Model
"""
from sqlalchemy import Column, String, Numeric, DateTime, Text, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.core.database import Base


class PaymentGateway(str, enum.Enum):
    PAYSTACK = "paystack"
    INTERSWITCH = "interswitch"


class PaymentStatusEnum(str, enum.Enum):
    PENDING = "pending"
    SUCCESS = "success"
    FAILED = "failed"
    REFUNDED = "refunded"


class Payment(Base):
    __tablename__ = "payments"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    loan_application_id = Column(String, ForeignKey("loan_applications.id"), unique=True, nullable=False)
    
    amount = Column(Numeric(15, 2), nullable=False)
    gateway = Column(SQLEnum(PaymentGateway), nullable=False)
    status = Column(SQLEnum(PaymentStatusEnum), default=PaymentStatusEnum.PENDING, nullable=False)
    
    # Gateway references
    gateway_reference = Column(String, nullable=True)
    gateway_response = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    paid_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    loan_application = relationship("LoanApplication", back_populates="payment")


"""
Payment Pydantic Schemas
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from decimal import Decimal

from app.models.payment import PaymentGateway, PaymentStatus


class PaymentInitiate(BaseModel):
    loan_application_id: str
    gateway: PaymentGateway = PaymentGateway.PAYSTACK


class PaymentResponse(BaseModel):
    id: str
    loan_application_id: str
    amount: Decimal
    gateway: PaymentGateway
    status: PaymentStatus
    gateway_reference: Optional[str] = None
    created_at: datetime
    paid_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class PaymentCallback(BaseModel):
    reference: str
    status: str
    gateway: str


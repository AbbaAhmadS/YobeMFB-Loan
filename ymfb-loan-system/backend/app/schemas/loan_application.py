"""
Loan Application Pydantic Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from decimal import Decimal

from app.models.loan_application import (
    ApplicationStatus, ApplicationType, AccountType, LoanPurpose, PaymentStatus
)


class LoanApplicationBase(BaseModel):
    application_type: ApplicationType
    name: str
    bvn: str
    nin: str
    phone: str
    address: str
    amount: Decimal
    period: int
    purpose: LoanPurpose


class LoanApplicationCreate(LoanApplicationBase):
    ministry: Optional[str] = None
    employee_id: Optional[str] = None
    months_to_deduct: Optional[str] = None
    ymfb_account_number: Optional[str] = None
    other_bank_account: Optional[str] = None
    account_type: Optional[AccountType] = None
    account_balance: Optional[Decimal] = None
    date_opened: Optional[datetime] = None
    accepted_terms: bool = False


class LoanApplicationUpdate(BaseModel):
    name: Optional[str] = None
    ministry: Optional[str] = None
    employee_id: Optional[str] = None
    bvn: Optional[str] = None
    nin: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    amount: Optional[Decimal] = None
    period: Optional[int] = None
    months_to_deduct: Optional[str] = None
    ymfb_account_number: Optional[str] = None
    other_bank_account: Optional[str] = None
    account_type: Optional[AccountType] = None
    account_balance: Optional[Decimal] = None
    date_opened: Optional[datetime] = None
    purpose: Optional[LoanPurpose] = None
    guarantor_id: Optional[str] = None
    accepted_terms: Optional[bool] = None


class LoanApplicationReview(BaseModel):
    action: str  # approve, decline, flag
    notes: Optional[str] = None
    approved_amount: Optional[Decimal] = None
    decline_reason: Optional[str] = None


class LoanApplicationResponse(LoanApplicationBase):
    id: str
    application_number: str
    user_id: str
    status: ApplicationStatus
    payment_status: PaymentStatus
    passport_photo: Optional[str] = None
    ministry: Optional[str] = None
    employee_id: Optional[str] = None
    nin_photo: Optional[str] = None
    signature: Optional[str] = None
    months_to_deduct: Optional[str] = None
    payment_slip: Optional[str] = None
    interest_rate: Optional[Decimal] = None
    ymfb_account_number: Optional[str] = None
    other_bank_account: Optional[str] = None
    account_type: Optional[AccountType] = None
    account_balance: Optional[Decimal] = None
    date_opened: Optional[datetime] = None
    guarantor_id: Optional[str] = None
    accepted_terms: bool
    decline_reason: Optional[str] = None
    review_notes: Optional[str] = None
    reviewed_by: Optional[str] = None
    approved_amount: Optional[Decimal] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    submitted_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


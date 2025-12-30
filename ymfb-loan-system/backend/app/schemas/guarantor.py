"""
Guarantor Pydantic Schemas
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from decimal import Decimal


class GuarantorBase(BaseModel):
    name: str
    known_for: str
    bvn: str
    phone: str
    address: str


class GuarantorCreate(GuarantorBase):
    employee_id: Optional[str] = None
    organization: Optional[str] = None
    position: Optional[str] = None
    basic_salary: Optional[Decimal] = None
    allowances: Optional[Decimal] = None
    other_income: Optional[Decimal] = None
    accepted_terms: bool = False


class GuarantorResponse(GuarantorBase):
    id: str
    employee_id: Optional[str] = None
    organization: Optional[str] = None
    position: Optional[str] = None
    basic_salary: Optional[Decimal] = None
    allowances: Optional[Decimal] = None
    other_income: Optional[Decimal] = None
    signature: Optional[str] = None
    accepted_terms: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


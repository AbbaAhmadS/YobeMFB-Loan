"""
Loan Application Model
"""
from sqlalchemy import Column, String, Integer, Numeric, Boolean, DateTime, Text, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.core.database import Base


class ApplicationStatus(str, enum.Enum):
    DRAFT = "draft"
    PENDING_PAYMENT = "pending_payment"
    PENDING_REVIEW = "pending_review"
    CREDIT_REVIEW = "credit_review"
    INTERNAL_AUDIT_REVIEW = "internal_audit_review"
    COO_REVIEW = "coo_review"
    OPERATIONS_REVIEW = "operations_review"
    MD_APPROVAL = "md_approval"
    APPROVED = "approved"
    DECLINED = "declined"
    FLAGGED = "flagged"


class ApplicationType(str, enum.Enum):
    INTERNAL = "internal"
    EXTERNAL = "external"


class AccountType(str, enum.Enum):
    SAVINGS = "savings"
    CURRENT = "current"
    FIXED_DEPOSIT = "fixed_deposit"


class LoanPurpose(str, enum.Enum):
    BUSINESS = "business"
    PERSONAL = "personal"
    EDUCATION = "education"
    MEDICAL = "medical"
    OTHER = "other"


class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    REFUNDED = "refunded"


class LoanApplication(Base):
    __tablename__ = "loan_applications"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    application_number = Column(String, unique=True, index=True, nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    
    # Application details
    application_type = Column(SQLEnum(ApplicationType), nullable=False)
    status = Column(SQLEnum(ApplicationStatus), default=ApplicationStatus.DRAFT, nullable=False)
    payment_status = Column(SQLEnum(PaymentStatus), default=PaymentStatus.PENDING, nullable=False)
    
    # Personal Information
    passport_photo = Column(String, nullable=True)
    name = Column(String, nullable=False)
    ministry = Column(String, nullable=True)
    employee_id = Column(String, nullable=True)
    bvn = Column(String, nullable=False)
    nin = Column(String, nullable=False)
    nin_photo = Column(String, nullable=True)
    phone = Column(String, nullable=False)
    address = Column(Text, nullable=False)
    signature = Column(String, nullable=True)
    
    # Loan Details
    amount = Column(Numeric(15, 2), nullable=False)
    period = Column(Integer, nullable=False)  # months
    months_to_deduct = Column(String, nullable=True)
    payment_slip = Column(String, nullable=True)
    interest_rate = Column(Numeric(5, 2), nullable=True)  # Set by Credit Dept
    
    # Bank Details
    ymfb_account_number = Column(String, nullable=True)
    other_bank_account = Column(String, nullable=True)
    account_type = Column(SQLEnum(AccountType), nullable=True)
    account_balance = Column(Numeric(15, 2), nullable=True)
    date_opened = Column(DateTime(timezone=True), nullable=True)
    
    # Purpose
    purpose = Column(SQLEnum(LoanPurpose), nullable=False)
    
    # Guarantor
    guarantor_id = Column(String, ForeignKey("guarantors.id"), nullable=True)
    
    # Terms
    accepted_terms = Column(Boolean, default=False, nullable=False)
    
    # Review fields
    decline_reason = Column(Text, nullable=True)
    review_notes = Column(Text, nullable=True)
    reviewed_by = Column(String, ForeignKey("users.id"), nullable=True)
    approved_amount = Column(Numeric(15, 2), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    submitted_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="loan_applications", foreign_keys=[user_id])
    guarantor = relationship("Guarantor", back_populates="loan_applications")
    reviewer = relationship("User", foreign_keys=[reviewed_by])
    payment = relationship("Payment", back_populates="loan_application", uselist=False)


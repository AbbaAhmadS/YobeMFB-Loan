"""
Account Opening Application Model
"""
from sqlalchemy import Column, String, Integer, Numeric, Boolean, DateTime, Text, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.core.database import Base


class AccountApplicationStatus(str, enum.Enum):
    DRAFT = "draft"
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    DECLINED = "declined"


class AccountApplication(Base):
    __tablename__ = "account_applications"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    application_number = Column(String, unique=True, index=True, nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    
    status = Column(SQLEnum(AccountApplicationStatus), default=AccountApplicationStatus.DRAFT, nullable=False)
    
    # Personal Information
    full_name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    address = Column(Text, nullable=False)
    bvn = Column(String, nullable=False)
    nin = Column(String, nullable=False)
    date_of_birth = Column(DateTime(timezone=True), nullable=True)
    
    # Account Details
    account_type = Column(String, nullable=False)
    initial_deposit = Column(Numeric(15, 2), nullable=True)
    
    # Documents
    passport_photo = Column(String, nullable=True)
    nin_photo = Column(String, nullable=True)
    signature = Column(String, nullable=True)
    
    # Review
    decline_reason = Column(Text, nullable=True)
    review_notes = Column(Text, nullable=True)
    reviewed_by = Column(String, ForeignKey("users.id"), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    submitted_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="account_applications", foreign_keys=[user_id])
    reviewer = relationship("User", foreign_keys=[reviewed_by])


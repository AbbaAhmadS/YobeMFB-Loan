"""
Guarantor Model
"""
from sqlalchemy import Column, String, Numeric, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.core.database import Base


class Guarantor(Base):
    __tablename__ = "guarantors"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Personal Information
    name = Column(String, nullable=False)
    known_for = Column(String, nullable=False)
    employee_id = Column(String, nullable=True)
    bvn = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    address = Column(Text, nullable=False)
    
    # Employment
    organization = Column(String, nullable=True)
    position = Column(String, nullable=True)
    
    # Income
    basic_salary = Column(Numeric(15, 2), nullable=True)
    allowances = Column(Numeric(15, 2), nullable=True)
    other_income = Column(Numeric(15, 2), nullable=True)
    
    # Signature
    signature = Column(String, nullable=True)
    accepted_terms = Column(Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    loan_applications = relationship("LoanApplication", back_populates="guarantor")


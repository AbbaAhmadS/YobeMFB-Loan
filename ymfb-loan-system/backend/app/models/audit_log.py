"""
Audit Log Model
"""
from sqlalchemy import Column, String, DateTime, Text, ForeignKey, Enum as SQLEnum, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.core.database import Base


class ActionType(str, enum.Enum):
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    APPROVE = "approve"
    DECLINE = "decline"
    FLAG = "flag"
    LOGIN = "login"
    LOGOUT = "logout"
    PAYMENT = "payment"


class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    
    action = Column(SQLEnum(ActionType), nullable=False)
    resource_type = Column(String, nullable=False)  # e.g., "loan_application", "user"
    resource_id = Column(String, nullable=True)
    
    details = Column(JSON, nullable=True)  # Store additional context
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")


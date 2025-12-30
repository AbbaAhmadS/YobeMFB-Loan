"""
Audit logging service
"""
from sqlalchemy.orm import Session
from typing import Optional, Dict
from fastapi import Request

from app.models.audit_log import AuditLog, ActionType


async def create_audit_log(
    db: Session,
    user_id: str,
    action: ActionType,
    resource_type: str,
    resource_id: Optional[str] = None,
    details: Optional[Dict] = None,
    request: Optional[Request] = None
):
    """Create an audit log entry"""
    ip_address = None
    user_agent = None
    
    if request:
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
    
    audit_log = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=details or {},
        ip_address=ip_address,
        user_agent=user_agent
    )
    
    db.add(audit_log)
    db.commit()
    
    return audit_log


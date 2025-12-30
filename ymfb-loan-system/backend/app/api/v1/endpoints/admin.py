"""
Admin endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from sqlalchemy import func, and_

from app.core.database import get_db
from app.core.security import require_role
from app.models.user import User, UserRole
from app.models.loan_application import LoanApplication, ApplicationStatus
from app.models.audit_log import AuditLog
from app.schemas.loan_application import LoanApplicationResponse
from app.schemas.user import UserResponse

router = APIRouter()


@router.get("/applications", response_model=List[LoanApplicationResponse])
async def get_all_applications(
    status: Optional[ApplicationStatus] = None,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(require_role([
        UserRole.CREDIT_DEPT, UserRole.INTERNAL_AUDIT, UserRole.COO,
        UserRole.OPERATIONS, UserRole.MANAGING_DIRECTOR
    ])),
    db: Session = Depends(get_db)
):
    """Get all loan applications (admin only)"""
    query = db.query(LoanApplication)
    
    if status:
        query = query.filter(LoanApplication.status == status)
    
    applications = query.order_by(LoanApplication.created_at.desc()).offset(skip).limit(limit).all()
    return applications


@router.get("/statistics")
async def get_statistics(
    current_user: User = Depends(require_role([
        UserRole.CREDIT_DEPT, UserRole.INTERNAL_AUDIT, UserRole.COO,
        UserRole.OPERATIONS, UserRole.MANAGING_DIRECTOR
    ])),
    db: Session = Depends(get_db)
):
    """Get system statistics"""
    total_applications = db.query(func.count(LoanApplication.id)).scalar()
    pending_applications = db.query(func.count(LoanApplication.id)).filter(
        LoanApplication.status == ApplicationStatus.PENDING_REVIEW
    ).scalar()
    approved_applications = db.query(func.count(LoanApplication.id)).filter(
        LoanApplication.status == ApplicationStatus.APPROVED
    ).scalar()
    declined_applications = db.query(func.count(LoanApplication.id)).filter(
        LoanApplication.status == ApplicationStatus.DECLINED
    ).scalar()
    
    total_amount = db.query(func.sum(LoanApplication.amount)).scalar() or 0
    
    return {
        "total_applications": total_applications,
        "pending_applications": pending_applications,
        "approved_applications": approved_applications,
        "declined_applications": declined_applications,
        "total_amount": float(total_amount)
    }


@router.get("/audit-logs")
async def get_audit_logs(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(require_role([
        UserRole.MANAGING_DIRECTOR, UserRole.INTERNAL_AUDIT
    ])),
    db: Session = Depends(get_db)
):
    """Get audit logs (MD and Internal Audit only)"""
    logs = db.query(AuditLog).order_by(
        AuditLog.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    return logs


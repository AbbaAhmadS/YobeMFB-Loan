"""
Loan Application endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from decimal import Decimal
import uuid

from app.core.database import get_db
from app.core.security import get_current_active_user, require_role
from app.core.config import settings
from app.models.user import User, UserRole
from app.models.loan_application import (
    LoanApplication, ApplicationStatus, ApplicationType, PaymentStatus
)
from app.schemas.loan_application import (
    LoanApplicationCreate, LoanApplicationUpdate, LoanApplicationResponse, LoanApplicationReview
)
from app.services.file_service import save_uploaded_file, ALLOWED_IMAGE_EXTENSIONS
from app.services.audit_service import create_audit_log, ActionType

router = APIRouter()


def generate_application_number() -> str:
    """Generate unique application number"""
    return f"YMFB-{uuid.uuid4().hex[:8].upper()}"


@router.post("/", response_model=LoanApplicationResponse, status_code=status.HTTP_201_CREATED)
async def create_loan_application(
    application_data: LoanApplicationCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new loan application"""
    application = LoanApplication(
        application_number=generate_application_number(),
        user_id=current_user.id,
        **application_data.dict(),
        status=ApplicationStatus.DRAFT
    )
    
    db.add(application)
    db.commit()
    db.refresh(application)
    
    await create_audit_log(
        db=db,
        user_id=current_user.id,
        action=ActionType.CREATE,
        resource_type="loan_application",
        resource_id=application.id,
        details={"application_number": application.application_number}
    )
    
    return application


@router.get("/", response_model=List[LoanApplicationResponse])
async def get_loan_applications(
    skip: int = 0,
    limit: int = 100,
    status: Optional[ApplicationStatus] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get loan applications (filtered by user role)"""
    query = db.query(LoanApplication)
    
    # Applicants can only see their own applications
    if current_user.role == UserRole.APPLICANT:
        query = query.filter(LoanApplication.user_id == current_user.id)
    
    # Admins can filter by status
    if status:
        query = query.filter(LoanApplication.status == status)
    
    applications = query.order_by(LoanApplication.created_at.desc()).offset(skip).limit(limit).all()
    return applications


@router.get("/{application_id}", response_model=LoanApplicationResponse)
async def get_loan_application(
    application_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific loan application"""
    application = db.query(LoanApplication).filter(LoanApplication.id == application_id).first()
    
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan application not found"
        )
    
    # Check access permissions
    if current_user.role == UserRole.APPLICANT and application.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this application"
        )
    
    return application


@router.put("/{application_id}", response_model=LoanApplicationResponse)
async def update_loan_application(
    application_id: str,
    application_data: LoanApplicationUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a loan application (only if in DRAFT status)"""
    application = db.query(LoanApplication).filter(LoanApplication.id == application_id).first()
    
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan application not found"
        )
    
    # Check access and status
    if current_user.role == UserRole.APPLICANT:
        if application.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this application"
            )
        if application.status != ApplicationStatus.DRAFT:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Can only update applications in DRAFT status"
            )
    
    # Update fields
    update_data = application_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(application, field, value)
    
    db.commit()
    db.refresh(application)
    
    await create_audit_log(
        db=db,
        user_id=current_user.id,
        action=ActionType.UPDATE,
        resource_type="loan_application",
        resource_id=application.id,
        details={"changes": update_data}
    )
    
    return application


@router.post("/{application_id}/upload-passport", response_model=LoanApplicationResponse)
async def upload_passport_photo(
    application_id: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Upload passport photo"""
    application = db.query(LoanApplication).filter(LoanApplication.id == application_id).first()
    
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    
    if current_user.role == UserRole.APPLICANT and application.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    file_path = await save_uploaded_file(file, subdirectory="passports")
    application.passport_photo = file_path
    
    db.commit()
    db.refresh(application)
    
    return application


@router.post("/{application_id}/upload-nin", response_model=LoanApplicationResponse)
async def upload_nin_photo(
    application_id: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Upload NIN photo"""
    application = db.query(LoanApplication).filter(LoanApplication.id == application_id).first()
    
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    
    if current_user.role == UserRole.APPLICANT and application.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    file_path = await save_uploaded_file(file, subdirectory="nin")
    application.nin_photo = file_path
    
    db.commit()
    db.refresh(application)
    
    return application


@router.post("/{application_id}/upload-signature", response_model=LoanApplicationResponse)
async def upload_signature(
    application_id: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Upload signature"""
    application = db.query(LoanApplication).filter(LoanApplication.id == application_id).first()
    
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    
    if current_user.role == UserRole.APPLICANT and application.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    file_path = await save_uploaded_file(file, subdirectory="signatures")
    application.signature = file_path
    
    db.commit()
    db.refresh(application)
    
    return application


@router.post("/{application_id}/submit")
async def submit_loan_application(
    application_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Submit loan application (moves to pending payment)"""
    application = db.query(LoanApplication).filter(LoanApplication.id == application_id).first()
    
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    
    if current_user.role != UserRole.APPLICANT or application.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    if application.status != ApplicationStatus.DRAFT:
        raise HTTPException(
            status_code=400,
            detail="Application has already been submitted"
        )
    
    # Validate required fields
    if not application.accepted_terms:
        raise HTTPException(status_code=400, detail="Terms must be accepted")
    
    application.status = ApplicationStatus.PENDING_PAYMENT
    from datetime import datetime
    application.submitted_at = datetime.utcnow()
    
    db.commit()
    
    await create_audit_log(
        db=db,
        user_id=current_user.id,
        action=ActionType.UPDATE,
        resource_type="loan_application",
        resource_id=application.id,
        details={"status": "submitted"}
    )
    
    return {"message": "Application submitted successfully", "status": application.status}


@router.post("/{application_id}/review", response_model=LoanApplicationResponse)
async def review_loan_application(
    application_id: str,
    review_data: LoanApplicationReview,
    current_user: User = Depends(require_role([
        UserRole.CREDIT_DEPT, UserRole.INTERNAL_AUDIT, UserRole.COO,
        UserRole.OPERATIONS, UserRole.MANAGING_DIRECTOR
    ])),
    db: Session = Depends(get_db)
):
    """Review loan application (admin only)"""
    application = db.query(LoanApplication).filter(LoanApplication.id == application_id).first()
    
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    
    action = review_data.action.lower()
    
    if action == "approve":
        # Move to next stage based on current status
        if application.status == ApplicationStatus.PENDING_REVIEW:
            application.status = ApplicationStatus.CREDIT_REVIEW
        elif application.status == ApplicationStatus.CREDIT_REVIEW:
            application.status = ApplicationStatus.INTERNAL_AUDIT_REVIEW
        elif application.status == ApplicationStatus.INTERNAL_AUDIT_REVIEW:
            application.status = ApplicationStatus.COO_REVIEW
        elif application.status == ApplicationStatus.COO_REVIEW:
            application.status = ApplicationStatus.OPERATIONS_REVIEW
        elif application.status == ApplicationStatus.OPERATIONS_REVIEW:
            application.status = ApplicationStatus.MD_APPROVAL
        elif application.status == ApplicationStatus.MD_APPROVAL:
            application.status = ApplicationStatus.APPROVED
        
        if review_data.approved_amount:
            application.approved_amount = review_data.approved_amount
    elif action == "decline":
        application.status = ApplicationStatus.DECLINED
        if review_data.decline_reason:
            application.decline_reason = review_data.decline_reason
    elif action == "flag":
        application.status = ApplicationStatus.FLAGGED
    
    application.reviewed_by = current_user.id
    if review_data.notes:
        application.review_notes = review_data.notes
    
    db.commit()
    db.refresh(application)
    
    await create_audit_log(
        db=db,
        user_id=current_user.id,
        action=ActionType.APPROVE if action == "approve" else ActionType.DECLINE if action == "decline" else ActionType.FLAG,
        resource_type="loan_application",
        resource_id=application.id,
        details={"action": action, "notes": review_data.notes}
    )
    
    return application


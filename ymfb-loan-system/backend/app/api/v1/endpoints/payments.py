"""
Payment endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from decimal import Decimal
from datetime import datetime

from app.core.database import get_db
from app.core.config import settings
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.loan_application import LoanApplication, ApplicationStatus, PaymentStatus
from app.models.payment import Payment, PaymentGateway, PaymentStatusEnum as PayStatus
from app.schemas.payment import PaymentInitiate, PaymentResponse, PaymentCallback
from app.services.payment_service import get_payment_service
from app.services.audit_service import create_audit_log, ActionType
import uuid

router = APIRouter()


@router.post("/initialize", response_model=dict)
async def initialize_payment(
    payment_data: PaymentInitiate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Initialize payment for loan application"""
    application = db.query(LoanApplication).filter(
        LoanApplication.id == payment_data.loan_application_id
    ).first()
    
    if not application:
        raise HTTPException(status_code=404, detail="Loan application not found")
    
    if application.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    if application.status != ApplicationStatus.PENDING_PAYMENT:
        raise HTTPException(
            status_code=400,
            detail="Application is not in pending payment status"
        )
    
    # Check if payment already exists
    existing_payment = db.query(Payment).filter(
        Payment.loan_application_id == payment_data.loan_application_id
    ).first()
    
    if existing_payment and existing_payment.status == PayStatus.SUCCESS:
        raise HTTPException(status_code=400, detail="Payment already completed")
    
    # Create or update payment record
    amount = Decimal(settings.APPLICATION_FEE)
    reference = f"YMFB-{uuid.uuid4().hex[:12].upper()}"
    
    if existing_payment:
        payment = existing_payment
        payment.amount = amount
        payment.gateway = payment_data.gateway
        payment.status = PayStatus.PENDING
    else:
        payment = Payment(
            loan_application_id=payment_data.loan_application_id,
            amount=amount,
            gateway=payment_data.gateway,
            status=PayStatus.PENDING,
            gateway_reference=reference
        )
        db.add(payment)
    
    db.commit()
    db.refresh(payment)
    
    # Initialize payment with gateway
    payment_service = get_payment_service(payment_data.gateway)
    payment_init = await payment_service.initialize_payment(
        amount=amount,
        email=current_user.email,
        reference=reference,
        metadata={"application_id": application.id, "user_id": current_user.id}
    )
    
    # Update payment with gateway reference
    payment.gateway_reference = payment_init.get("reference", reference)
    db.commit()
    
    await create_audit_log(
        db=db,
        user_id=current_user.id,
        action=ActionType.PAYMENT,
        resource_type="payment",
        resource_id=payment.id,
        details={"gateway": payment_data.gateway.value, "amount": str(amount)}
    )
    
    return {
        "authorization_url": payment_init.get("authorization_url"),
        "reference": payment.gateway_reference,
        "amount": str(amount)
    }


@router.post("/verify/{reference}", response_model=PaymentResponse)
async def verify_payment(
    reference: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Verify payment status"""
    payment = db.query(Payment).filter(Payment.gateway_reference == reference).first()
    
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    if payment.loan_application.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Verify with payment gateway
    payment_service = get_payment_service(payment.gateway)
    verification = await payment_service.verify_payment(reference)
    
    # Update payment status
    if verification["status"] == "success":
        payment.status = PayStatus.SUCCESS
        payment.paid_at = datetime.utcnow()
        payment.gateway_response = verification.get("gateway_response")
        
        # Update loan application status
        application = payment.loan_application
        application.payment_status = PaymentStatus.PAID
        application.status = ApplicationStatus.PENDING_REVIEW
        
        db.commit()
        
        await create_audit_log(
            db=db,
            user_id=current_user.id,
            action=ActionType.PAYMENT,
            resource_type="payment",
            resource_id=payment.id,
            details={"status": "verified", "verified": True}
        )
    else:
        payment.status = PayStatus.FAILED
        payment.gateway_response = verification.get("gateway_response")
        db.commit()
    
    db.refresh(payment)
    return payment


@router.post("/callback", status_code=status.HTTP_200_OK)
async def payment_callback(
    callback_data: PaymentCallback,
    request: Request,
    db: Session = Depends(get_db)
):
    """Payment gateway callback endpoint"""
    payment = db.query(Payment).filter(
        Payment.gateway_reference == callback_data.reference
    ).first()
    
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    # Verify with gateway
    payment_service = get_payment_service(PaymentGateway(callback_data.gateway))
    verification = await payment_service.verify_payment(callback_data.reference)
    
    if verification["status"] == "success":
        payment.status = PayStatus.SUCCESS
        payment.paid_at = datetime.utcnow()
        payment.gateway_response = verification.get("gateway_response")
        
        # Update loan application
        application = payment.loan_application
        application.payment_status = PaymentStatus.PAID
        application.status = ApplicationStatus.PENDING_REVIEW
        
        db.commit()
    
    return {"status": "ok"}


"""
PDF Generation endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import os
from pathlib import Path

from app.core.database import get_db
from app.core.config import settings
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.loan_application import LoanApplication
from app.services.pdf_service import generate_loan_application_pdf

router = APIRouter()


@router.get("/{application_id}/pdf")
async def generate_pdf(
    application_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Generate PDF for loan application"""
    application = db.query(LoanApplication).filter(LoanApplication.id == application_id).first()
    
    if not application:
        raise HTTPException(status_code=404, detail="Loan application not found")
    
    # Check access permissions
    if current_user.role.value == "applicant" and application.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this application")
    
    # Generate PDF
    pdf_dir = Path(settings.UPLOAD_DIR) / "pdfs"
    pdf_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = pdf_dir / f"{application.application_number}.pdf"
    
    generate_loan_application_pdf(application, str(pdf_path))
    
    return FileResponse(
        path=str(pdf_path),
        filename=f"{application.application_number}.pdf",
        media_type="application/pdf"
    )


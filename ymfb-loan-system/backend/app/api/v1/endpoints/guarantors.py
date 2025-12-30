"""
Guarantor endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.guarantor import Guarantor
from app.schemas.guarantor import GuarantorCreate, GuarantorResponse
from app.services.file_service import save_uploaded_file
from app.services.audit_service import create_audit_log, ActionType

router = APIRouter()


@router.post("/", response_model=GuarantorResponse, status_code=status.HTTP_201_CREATED)
async def create_guarantor(
    guarantor_data: GuarantorCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new guarantor"""
    # Check if guarantor with same BVN exists
    existing = db.query(Guarantor).filter(Guarantor.bvn == guarantor_data.bvn).first()
    
    if existing:
        # Return existing guarantor (reuse)
        return existing
    
    guarantor = Guarantor(**guarantor_data.dict())
    db.add(guarantor)
    db.commit()
    db.refresh(guarantor)
    
    await create_audit_log(
        db=db,
        user_id=current_user.id,
        action=ActionType.CREATE,
        resource_type="guarantor",
        resource_id=guarantor.id
    )
    
    return guarantor


@router.get("/", response_model=List[GuarantorResponse])
async def get_guarantors(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get list of guarantors"""
    guarantors = db.query(Guarantor).offset(skip).limit(limit).all()
    return guarantors


@router.get("/{guarantor_id}", response_model=GuarantorResponse)
async def get_guarantor(
    guarantor_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific guarantor"""
    guarantor = db.query(Guarantor).filter(Guarantor.id == guarantor_id).first()
    
    if not guarantor:
        raise HTTPException(status_code=404, detail="Guarantor not found")
    
    return guarantor


@router.post("/{guarantor_id}/upload-signature", response_model=GuarantorResponse)
async def upload_guarantor_signature(
    guarantor_id: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Upload guarantor signature"""
    guarantor = db.query(Guarantor).filter(Guarantor.id == guarantor_id).first()
    
    if not guarantor:
        raise HTTPException(status_code=404, detail="Guarantor not found")
    
    file_path = await save_uploaded_file(file, subdirectory="signatures")
    guarantor.signature = file_path
    
    db.commit()
    db.refresh(guarantor)
    
    return guarantor


"""
API Router
"""
from fastapi import APIRouter

from app.api.v1.endpoints import auth, loan_applications, payments, guarantors, admin, pdf

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(loan_applications.router, prefix="/loan-applications", tags=["Loan Applications"])
api_router.include_router(pdf.router, prefix="/loan-applications", tags=["PDF"])
api_router.include_router(payments.router, prefix="/payments", tags=["Payments"])
api_router.include_router(guarantors.router, prefix="/guarantors", tags=["Guarantors"])
api_router.include_router(admin.router, prefix="/admin", tags=["Admin"])


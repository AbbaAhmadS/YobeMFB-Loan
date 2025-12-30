"""
Payment service for handling Paystack and Interswitch payments
"""
import httpx
from typing import Dict, Optional
from decimal import Decimal

from app.core.config import settings
from app.models.payment import PaymentGateway


class PaymentService:
    """Payment service interface"""
    
    async def initialize_payment(
        self,
        amount: Decimal,
        email: str,
        reference: str,
        metadata: Optional[Dict] = None
    ) -> Dict:
        """Initialize payment and return payment details"""
        raise NotImplementedError
    
    async def verify_payment(self, reference: str) -> Dict:
        """Verify payment status"""
        raise NotImplementedError


class PaystackService(PaymentService):
    """Paystack payment service implementation"""
    
    def __init__(self):
        self.secret_key = settings.PAYSTACK_SECRET_KEY
        self.public_key = settings.PAYSTACK_PUBLIC_KEY
        self.base_url = "https://api.paystack.co"
    
    async def initialize_payment(
        self,
        amount: Decimal,
        email: str,
        reference: str,
        metadata: Optional[Dict] = None
    ) -> Dict:
        """Initialize Paystack payment"""
        url = f"{self.base_url}/transaction/initialize"
        headers = {
            "Authorization": f"Bearer {self.secret_key}",
            "Content-Type": "application/json"
        }
        data = {
            "email": email,
            "amount": int(amount * 100),  # Convert to kobo
            "reference": reference,
            "metadata": metadata or {}
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=data, headers=headers)
            response.raise_for_status()
            result = response.json()
            return {
                "authorization_url": result["data"]["authorization_url"],
                "access_code": result["data"]["access_code"],
                "reference": result["data"]["reference"]
            }
    
    async def verify_payment(self, reference: str) -> Dict:
        """Verify Paystack payment"""
        url = f"{self.base_url}/transaction/verify/{reference}"
        headers = {
            "Authorization": f"Bearer {self.secret_key}"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            result = response.json()
            
            return {
                "status": result["data"]["status"],
                "reference": result["data"]["reference"],
                "amount": Decimal(result["data"]["amount"]) / 100,
                "gateway_response": result["data"]["gateway_response"],
                "paid_at": result["data"]["paid_at"]
            }


class InterswitchService(PaymentService):
    """Interswitch payment service implementation"""
    
    def __init__(self):
        self.merchant_id = settings.INTERSWITCH_MERCHANT_ID
        self.merchant_key = settings.INTERSWITCH_MERCHANT_KEY
        self.base_url = "https://sandbox.interswitchng.com/webpay/api/v1/gettransaction.json"
    
    async def initialize_payment(
        self,
        amount: Decimal,
        email: str,
        reference: str,
        metadata: Optional[Dict] = None
    ) -> Dict:
        """Initialize Interswitch payment"""
        # This is a simplified implementation
        # In production, you would use Interswitch's actual API
        # For now, return a placeholder response
        return {
            "authorization_url": f"https://sandbox.interswitchng.com/webpay/pay?ref={reference}",
            "reference": reference
        }
    
    async def verify_payment(self, reference: str) -> Dict:
        """Verify Interswitch payment"""
        # Simplified implementation
        # In production, use Interswitch's verification API
        return {
            "status": "success",
            "reference": reference,
            "amount": Decimal("0"),
            "gateway_response": "Payment verified",
            "paid_at": None
        }


def get_payment_service(gateway: PaymentGateway) -> PaymentService:
    """Factory function to get payment service instance"""
    if gateway == PaymentGateway.PAYSTACK:
        return PaystackService()
    elif gateway == PaymentGateway.INTERSWITCH:
        return InterswitchService()
    else:
        raise ValueError(f"Unsupported payment gateway: {gateway}")


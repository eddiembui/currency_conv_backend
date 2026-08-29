from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field

class ConvertRequest(BaseModel):
    fro: str = Field(..., min_length=3, max_length=3, description="Base currency code (e.g., USD)")
    to: str = Field(..., min_length=3, max_length=3, description="Target currency code (e.g., KES)")
    amount: Decimal = Field(..., gt=0, description="Amount must be positive")

class ConvertResponse(BaseModel):
    base_code: str
    target_code: str
    original_amount: Decimal
    converted_amount: Decimal
    conversion_rate: Decimal
    rate_source: str
    created_at: datetime

class AuditLogResponse(BaseModel):
    id: int
    base_code: str
    target_code: str
    original_amount: Decimal
    converted_amount: Decimal
    conversion_rate: Decimal
    rate_source: str
    created_at: datetime

    class Config:
        from_attributes = True
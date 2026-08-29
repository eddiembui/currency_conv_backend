from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Numeric, DateTime
from database import Base

def utc_now():
    return datetime.now(timezone.utc)

class CachedRate(Base):
    __tablename__ = "cached_rates"

    id = Column(Integer, primary_key=True, index=True)
    base_code = Column(String(3), nullable=False, index=True)
    target_code = Column(String(3), nullable=False, index=True)
    conversion_rate = Column(Numeric(18, 6), nullable=False)
    last_updated = Column(DateTime, default=utc_now)


class ConversionAudit(Base):
    __tablename__ = "conversion_audits"

    id = Column(Integer, primary_key=True, index=True)
    base_code = Column(String(3), nullable=False)
    target_code = Column(String(3), nullable=False)
    original_amount = Column(Numeric(18, 4), nullable=False)
    converted_amount = Column(Numeric(18, 4), nullable=False)
    conversion_rate = Column(Numeric(18, 6), nullable=False)
    rate_source = Column(String(20), nullable=False)  # 'CACHE' or 'LIVE_API'
    created_at = Column(DateTime, default=utc_now)
import os
import requests
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
import models

load_dotenv()
API_URL = os.getenv("API_URL", "https://open.er-api.com/v6/latest/")

CACHE_EXPIRATION_HOURS = 1

def fetch_exchange_rate(base: str, quote: str, db: Session):
    base = base.upper()
    quote = quote.upper()

    if base == quote:
        return Decimal("1.0"), "LOCAL"

    now = datetime.now(timezone.utc)
    
    # 1. Check Database Cache
    cached = db.query(models.CachedRate).filter(
        models.CachedRate.base_code == base,
        models.CachedRate.target_code == quote
    ).first()

    if cached:
        cache_time = cached.last_updated.replace(tzinfo=timezone.utc)
        if now - cache_time < timedelta(hours=CACHE_EXPIRATION_HOURS):
            return Decimal(str(cached.conversion_rate)), "CACHE"

    # 2. Live API Fetch
    endpoint = f"{API_URL}{base}/{quote}" if API_URL.endswith("/") else f"{API_URL}/{base}/{quote}"
    
    try:
        response = requests.get(endpoint, timeout=5)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as exc:
        if cached:
            return Decimal(str(cached.conversion_rate)), "STALE_CACHE"
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Exchange rate provider unavailable and no cache found."
        ) from exc

    # Error handling ported from your original script[cite: 1]
    if data.get("result") == "error":
        error_type = data.get("error-type")
        if error_type == "unsupported-code":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported currency code.")
        elif error_type == "quota-reached":
            raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="API request limit reached.")
        else:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error fetching exchange rate.")

    rate_val = data.get("conversion_rate") or data.get("rates", {}).get(quote)
    if not rate_val:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Currency '{quote}' not found in response.")

    fresh_rate = Decimal(str(rate_val))

    # 3. Update or Insert Cache in Database
    if cached:
        cached.conversion_rate = fresh_rate
        cached.last_updated = now
    else:
        new_cached_entry = models.CachedRate(
            base_code=base,
            target_code=quote,
            conversion_rate=fresh_rate,
            last_updated=now
        )
        db.add(new_cached_entry)

    db.commit()
    return fresh_rate, "LIVE_API"


def process_conversion(base: str, quote: str, amount: Decimal, db: Session):
    rate, source = fetch_exchange_rate(base, quote, db)

    # Precision arithmetic using Decimal[cite: 1]
    converted_amount = (amount * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    # Store transaction in audit table
    audit_entry = models.ConversionAudit(
        base_code=base.upper(),
        target_code=quote.upper(),
        original_amount=amount,
        converted_amount=converted_amount,
        conversion_rate=rate,
        rate_source=source
    )
    db.add(audit_entry)
    db.commit()
    db.refresh(audit_entry)

    return {
        "base_code": audit_entry.base_code,
        "target_code": audit_entry.target_code,
        "original_amount": audit_entry.original_amount,
        "converted_amount": audit_entry.converted_amount,
        "conversion_rate": audit_entry.conversion_rate,
        "rate_source": audit_entry.rate_source,
        "created_at": audit_entry.created_at
    }
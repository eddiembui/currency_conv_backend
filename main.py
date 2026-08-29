from typing import List
from fastapi import FastAPI, Depends, Query
from sqlalchemy.orm import Session
from database import engine, Base, get_db
import models, schemas, services

# Initialize tables on launch
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Fintech Currency Exchange & Auditing Engine",
    description="REST API providing high-precision currency conversion, automated rate caching, and audit trails.",
    version="1.0.0"
)

@app.get("/health", tags=["Monitoring"])
def health():
    return {"status": "healthy"}

@app.post("/api/v1/convert", response_model=schemas.ConvertResponse, tags=["Conversions"])
def convert(payload: schemas.ConvertRequest, db: Session = Depends(get_db)):
    return services.process_conversion(
        base=payload.fro,
        quote=payload.to,
        amount=payload.amount,
        db=db
    )

@app.get("/api/v1/history", response_model=List[schemas.AuditLogResponse], tags=["Audit Logs"])
def get_history(
    limit: int = Query(10, ge=1, le=100, description="Number of recent logs to fetch"),
    db: Session = Depends(get_db)
):
    return db.query(models.ConversionAudit)\
        .order_by(models.ConversionAudit.created_at.desc())\
        .limit(limit)\
        .all()
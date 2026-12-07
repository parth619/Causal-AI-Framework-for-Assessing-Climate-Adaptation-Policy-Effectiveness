"""
CAFE-MH Research Report Generation Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.models.database import get_db
from backend.app.schemas.api import ReportGenerateRequest, ReportResponse
from backend.app.services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["Research Reports"])

@router.post("/generate", response_model=ReportResponse)
def generate_report(req: ReportGenerateRequest, db: Session = Depends(get_db)):
    try:
        report = ReportService.generate_research_report(
            db, analysis_run_id=req.analysis_run_id, format_type=req.format
        )
        return report
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

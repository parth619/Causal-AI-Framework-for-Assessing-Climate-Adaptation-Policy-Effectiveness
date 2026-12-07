"""
CAFE-MH Counterfactual Scenario Simulation Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.models.database import get_db
from backend.app.schemas.api import CounterfactualRequest, CounterfactualResponse
from backend.app.services.analysis_service import AnalysisService

router = APIRouter(prefix="/counterfactual", tags=["Counterfactual Simulator"])

@router.post("/run", response_model=CounterfactualResponse)
def simulate_counterfactual_scenario(
    req: CounterfactualRequest,
    db: Session = Depends(get_db)
):
    """
    Simulates district-level potential outcome Y(1) vs Y(0)
    with bounded support verification.
    """
    try:
        res = AnalysisService.simulate_counterfactual(db, req)
        return res
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

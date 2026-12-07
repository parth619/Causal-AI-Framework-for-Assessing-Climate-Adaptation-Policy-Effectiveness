"""
CAFE-MH Policy Recommendations Endpoints
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.models.database import get_db
from backend.app.models.entities import AnalysisRun, PolicyRecommendationRecord
from backend.app.schemas.api import PolicyRecommendationResponse

router = APIRouter(prefix="/recommendations", tags=["Policy Recommendations"])

@router.get("/{analysis_id}", response_model=List[PolicyRecommendationResponse])
def get_recommendations_for_run(analysis_id: int, db: Session = Depends(get_db)):
    run = db.query(AnalysisRun).filter(AnalysisRun.id == analysis_id).first()
    if not run:
        raise HTTPException(status_code=404, detail=f"Analysis ID {analysis_id} not found.")
        
    recs = run.recommendations
    return [
        PolicyRecommendationResponse(
            recommendation_id=f"REC_{r.id}",
            policy_name=r.policy_name,
            action_type=r.action_type,
            priority_level=r.priority_level,
            headline=r.headline,
            evidence_summary=r.evidence_summary,
            causal_effect_magnitude=r.causal_effect_magnitude,
            statistical_robustness=r.statistical_robustness,
            top_beneficiary_districts=r.top_beneficiary_districts or [],
            districts_with_uncertain_effects=r.districts_with_uncertain_effects or [],
            policy_caveats=r.policy_caveats or [],
            sdg_alignment=r.sdg_alignment
        ) for r in recs
    ]

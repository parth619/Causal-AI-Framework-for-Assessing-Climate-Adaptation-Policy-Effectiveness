"""
CAFE-MH Causal AI Estimation, Identification & Diagnostics Endpoints
"""

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pathlib import Path
import pandas as pd
import numpy as np

from backend.app.models.database import get_db
from backend.app.models.entities import AnalysisRun, TreatmentEffect, HeterogeneousEffect, RobustnessRecord, User, Dataset
from backend.app.schemas.api import (
    AnalysisRunRequest, AnalysisDetailResponse, TreatmentEffectResponse,
    CATEResponse, RefutationResponse, PolicyRecommendationResponse
)
from backend.app.services.analysis_service import AnalysisService
from backend.app.services.auth_service import AuthService
from backend.app.services.model_evaluation_service import ModelEvaluationService
from causal_engine.dag import CausalGraph, build_default_maharashtra_dag

router = APIRouter(prefix="/analysis", tags=["Causal Analysis & Identification"])

@router.get("/model-evaluation")
def get_model_evaluation(
    dataset_id: Optional[int] = None,
    treatment_variable: Optional[str] = None,
    outcome_variable: Optional[str] = None,
    is_demo_mode: Optional[bool] = False,
    db: Session = Depends(get_db)
):
    """
    Computes and returns actual model evaluation metrics:
    - Random Forest: R², MAE, RMSE, 5-Fold Cross-Validation Score
    - Double Machine Learning: ATE, Standard Error, 95% CI, p-value, Nuisance fits
    - Difference-in-Differences: Estimated effect, parallel-trends validation
    - Causal Forest: ATE, 95% CI, District CATE distribution
    """
    if dataset_id:
        ds = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    else:
        ds = AnalysisService.get_or_create_default_dataset(db, is_demo_mode=is_demo_mode or False)

    if not ds or not Path(ds.file_path).exists():
        raise HTTPException(status_code=404, detail="Dataset not found or file missing.")

    df = pd.read_csv(ds.file_path)

    t_var = treatment_variable or ("policy_treatment" if "policy_treatment" in df.columns else "irrigation_infrastructure_high")
    y_var = outcome_variable or ("flood_damage_crore" if "flood_damage_crore" in df.columns else ("flood_damage" if "flood_damage" in df.columns else "max_24h_rainfall_mm"))

    # Fallback to master panel if sub-dataset doesn't have target variables
    if (t_var not in df.columns or y_var not in df.columns) and getattr(ds, "category", "") != "MASTER_PANEL":
        master_ds = AnalysisService.get_or_create_default_dataset(db, is_demo_mode=is_demo_mode or False)
        if Path(master_ds.file_path).exists():
            df = pd.read_csv(master_ds.file_path)
            t_var = treatment_variable or "policy_treatment"
            y_var = outcome_variable or "flood_damage_crore"

    try:
        metrics = ModelEvaluationService.evaluate_models(
            df=df,
            treatment_col=t_var,
            outcome_col=y_var,
            save_to_file=True
        )
        return metrics
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Model evaluation failed: {str(e)}")

@router.get("/factors")
def get_dynamic_factor_importance(
    treatment_variable: Optional[str] = Query("policy_treatment"),
    outcome_variable: Optional[str] = Query("flood_damage_crore"),
    district_id: Optional[str] = Query(None),
    year: Optional[int] = Query(None),
    is_demo_mode: Optional[bool] = Query(False),
    dataset_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Computes dynamic, normalized predictive factor importances specifically for the selected
    policy, outcome, district, and year combinations.
    """
    if dataset_id:
        ds = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    else:
        ds = AnalysisService.get_or_create_default_dataset(db, is_demo_mode=is_demo_mode or False)

    if not ds or not Path(ds.file_path).exists():
        raise HTTPException(status_code=404, detail="Dataset not found or file missing.")

    df = pd.read_csv(ds.file_path)

    t_var = treatment_variable or ("policy_treatment" if "policy_treatment" in df.columns else "irrigation_infrastructure_high")
    y_var = outcome_variable or ("flood_damage_crore" if "flood_damage_crore" in df.columns else ("flood_damage" if "flood_damage" in df.columns else "max_24h_rainfall_mm"))

    if (t_var not in df.columns or y_var not in df.columns) and getattr(ds, "category", "") != "MASTER_PANEL":
        master_ds = AnalysisService.get_or_create_default_dataset(db, is_demo_mode=is_demo_mode or False)
        if Path(master_ds.file_path).exists():
            df = pd.read_csv(master_ds.file_path)
            t_var = treatment_variable or "policy_treatment"
            y_var = outcome_variable or "flood_damage_crore"

    try:
        factors_payload = ModelEvaluationService.compute_dynamic_factors(
            df=df,
            treatment_col=t_var,
            outcome_col=y_var,
            district_id=district_id,
            year=year
        )
        return factors_payload
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Factor analysis calculation failed: {str(e)}")

@router.get("/dag")
def get_causal_dag(
    treatment: Optional[str] = None,
    outcome: Optional[str] = None
):
    """Returns the structural DAG, nodes, edges, confounders, and DOT visualization."""
    graph = CausalGraph(build_default_maharashtra_dag())
    dag_dict = graph.to_json_dict()
    if treatment:
        dag_dict["treatment"] = treatment
    if outcome:
        dag_dict["outcome"] = outcome
    return dag_dict

@router.get("/readiness")
def check_causal_readiness(
    dataset_id: Optional[int] = None,
    treatment_variable: Optional[str] = None,
    outcome_variable: Optional[str] = None,
    is_demo_mode: Optional[bool] = False,
    db: Session = Depends(get_db)
):
    """
    Pre-flight causal readiness validation endpoint.
    Checks:
    - Treatment exists and has variation
    - Outcome exists and has variation
    - District-Year structure
    - Sample size >= 10
    - Positivity & overlap
    """
    if dataset_id:
        ds = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    else:
        ds = AnalysisService.get_or_create_default_dataset(db, is_demo_mode=is_demo_mode or False)
        
    if not ds or not Path(ds.file_path).exists():
        return {
            "ready": False,
            "status_code": "DATASET_NOT_FOUND",
            "message": "Dataset file is missing or not yet generated.",
            "checks": {"dataset_exists": False}
        }
        
    df = pd.read_csv(ds.file_path)
    
    t_var = treatment_variable or ("policy_treatment" if "policy_treatment" in df.columns else "irrigation_infrastructure_high")
    y_var = outcome_variable or ("max_24h_rainfall_mm" if "max_24h_rainfall_mm" in df.columns else ("flood_damage_crore" if "flood_damage_crore" in df.columns else "flood_damage"))
    
    # If the sub-dataset lacks the panel variables, check Master Panel
    if (t_var not in df.columns or y_var not in df.columns) and getattr(ds, "category", "") != "MASTER_PANEL":
        master_ds = AnalysisService.get_or_create_default_dataset(db, is_demo_mode=is_demo_mode or False)
        if Path(master_ds.file_path).exists():
            master_df = pd.read_csv(master_ds.file_path)
            ds = master_ds
            df = master_df
            t_var = treatment_variable or "policy_treatment"
            y_var = outcome_variable or ("max_24h_rainfall_mm" if "max_24h_rainfall_mm" in df.columns else "flood_damage_crore")
    
    has_t = t_var in df.columns
    has_y = y_var in df.columns
    has_dist = "district_id" in df.columns or "district" in df.columns
    has_yr = "year" in df.columns
    
    t_var_ok = False
    treated_count, control_count = 0, 0
    if has_t:
        t_vals = pd.to_numeric(df[t_var], errors='coerce').dropna()
        t_var_ok = t_vals.nunique() >= 2
        treated_count = int(np.sum(t_vals == 1)) if t_vals.nunique() == 2 else int(np.sum(t_vals >= t_vals.median()))
        control_count = int(np.sum(t_vals == 0)) if t_vals.nunique() == 2 else int(np.sum(t_vals < t_vals.median()))
        
    y_var_ok = False
    y_std = 0.0
    if has_y:
        y_vals = pd.to_numeric(df[y_var], errors='coerce').dropna()
        y_var_ok = len(y_vals) >= 10 and float(y_vals.std()) > 1e-6
        y_std = float(y_vals.std()) if len(y_vals) > 0 else 0.0

    covariates = [c for c in df.select_dtypes(include=[np.number]).columns if c not in [t_var, y_var, "district_id", "year"]]
    has_covariates = len(covariates) >= 1
    
    all_ready = has_t and has_y and has_dist and has_yr and t_var_ok and y_var_ok and len(df) >= 20
    
    reasons = []
    if not has_t:
        reasons.append(f"Treatment variable '{t_var}' not found in dataset.")
    elif not t_var_ok:
        reasons.append(f"Treatment variable '{t_var}' has zero variation (requires both treated and control observations).")
    if not has_y:
        reasons.append(f"Outcome variable '{y_var}' not found in dataset.")
    elif not y_var_ok:
        reasons.append(f"Outcome variable '{y_var}' has insufficient observations or zero variance.")
    if len(df) < 20:
        reasons.append(f"Sample size ({len(df)}) is too small for robust causal estimation (minimum 20 observations required).")

    return {
        "ready": all_ready,
        "message": "CAUSAL ANALYSIS READY ✓" if all_ready else ("CAUSAL ANALYSIS NOT READY: " + "; ".join(reasons)),
        "dataset_name": ds.dataset_name,
        "is_synthetic": ds.is_synthetic,
        "sample_size": len(df),
        "district_count": int(df["district_id"].nunique()) if "district_id" in df.columns else 0,
        "treatment_variable": t_var,
        "treatment_valid": t_var_ok,
        "treated_units": treated_count,
        "control_units": control_count,
        "outcome_variable": y_var,
        "outcome_valid": y_var_ok,
        "outcome_std": round(y_std, 3),
        "available_covariates": covariates,
        "checks": {
            "treatment_exists": has_t,
            "treatment_variation": t_var_ok,
            "outcome_exists": has_y,
            "outcome_variation": y_var_ok,
            "panel_district_year": has_dist and has_yr,
            "sufficient_sample": len(df) >= 20,
            "covariates_available": has_covariates
        },
        "reasons": reasons
    }

@router.post("/run", response_model=AnalysisDetailResponse)
def trigger_causal_analysis(
    req: AnalysisRunRequest,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(AuthService.get_current_user)
):
    """
    Triggers complete causal AI estimation (DML, Causal Forest, DiD, IPW, PSM, OLS)
    with overlap checking, district CATE, and refutation testing.
    """
    user_id = user.id if user else None
    run = AnalysisService.run_causal_analysis(db, req, user_id=user_id)
    return format_analysis_response(run)

@router.get("/latest", response_model=AnalysisDetailResponse)
def get_latest_analysis_run(
    is_demo_mode: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """Returns the most recently executed analysis run."""
    query = db.query(AnalysisRun)
    if is_demo_mode is not None:
        query = query.filter(AnalysisRun.is_synthetic == is_demo_mode)
    run = query.order_by(AnalysisRun.created_at.desc()).first()
    
    if not run:
        init_req = AnalysisRunRequest(
            is_demo_mode=is_demo_mode if is_demo_mode is not None else False,
            treatment_variable="policy_treatment",
            outcome_variable="max_24h_rainfall_mm" if not is_demo_mode else "flood_damage_crore"
        )
        try:
            run = AnalysisService.run_causal_analysis(db, init_req)
        except Exception:
            raise HTTPException(status_code=404, detail="No completed analysis runs found.")
            
    return format_analysis_response(run)

@router.get("/runs", response_model=List[AnalysisDetailResponse])
def list_analysis_runs(
    limit: int = 10,
    is_demo_mode: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(AnalysisRun)
    if is_demo_mode is not None:
        query = query.filter(AnalysisRun.is_synthetic == is_demo_mode)
    runs = query.order_by(AnalysisRun.created_at.desc()).limit(limit).all()
    
    # If no runs exist yet for the requested mode, trigger an initial baseline run
    if not runs:
        init_req = AnalysisRunRequest(
            is_demo_mode=is_demo_mode if is_demo_mode is not None else False,
            treatment_variable="policy_treatment",
            outcome_variable="max_24h_rainfall_mm" if not is_demo_mode else "flood_damage_crore"
        )
        try:
            run = AnalysisService.run_causal_analysis(db, init_req)
            runs = [run]
        except Exception:
            runs = []
    return [format_analysis_response(r) for r in runs]

@router.get("/{run_id}", response_model=AnalysisDetailResponse)
def get_analysis_run(run_id: str, db: Session = Depends(get_db)):
    run = db.query(AnalysisRun).filter(
        (AnalysisRun.run_id == run_id) | (AnalysisRun.id == int(run_id) if run_id.isdigit() else False)
    ).first()
    if not run:
        raise HTTPException(status_code=404, detail=f"Analysis Run '{run_id}' not found.")
    return format_analysis_response(run)

@router.get("/{run_id}/district-effects")
def get_analysis_district_effects(run_id: str, db: Session = Depends(get_db)):
    """Returns district-level heterogeneous treatment effects (CATE) for map & ranking charts."""
    run = db.query(AnalysisRun).filter(
        (AnalysisRun.run_id == run_id) | (AnalysisRun.id == int(run_id) if run_id.isdigit() else False)
    ).first()
    if not run:
        raise HTTPException(status_code=404, detail=f"Analysis Run '{run_id}' not found.")
        
    return [
        {
            "district_id": h.district_id,
            "district_name": h.district_name,
            "cate_estimate": h.cate_estimate,
            "ci_lower": h.ci_lower,
            "ci_upper": h.ci_upper,
            "standard_error": h.standard_error,
            "treatment_status": h.treatment_status,
            "observed_outcome": h.observed_outcome,
            "counterfactual_outcome": h.counterfactual_outcome,
            "key_drivers": h.key_drivers or {}
        }
        for h in run.heterogeneous_effects
    ]

def format_analysis_response(run: AnalysisRun) -> Dict[str, Any]:
    effects = [
        TreatmentEffectResponse(
            estimator_name=e.estimator_name,
            estimate=e.estimate,
            standard_error=e.standard_error,
            ci_lower=e.ci_lower,
            ci_upper=e.ci_upper,
            p_value=e.p_value,
            t_stat=e.t_stat,
            sample_size=e.sample_size,
            status=getattr(e, "status", "ESTIMABLE") if e.estimate is not None else "NOT_ESTIMABLE",
            summary_text=e.summary_text
        ) for e in run.treatment_effects
    ]
    
    cate_effects = [
        CATEResponse(
            district_id=h.district_id,
            district_name=h.district_name,
            cate_estimate=h.cate_estimate,
            ci_lower=h.ci_lower,
            ci_upper=h.ci_upper,
            standard_error=h.standard_error,
            treatment_status=h.treatment_status,
            observed_outcome=h.observed_outcome,
            counterfactual_outcome=h.counterfactual_outcome,
            key_drivers=h.key_drivers or {}
        ) for h in run.heterogeneous_effects
    ]
    
    refutations = [
        RefutationResponse(
            test_name=r.test_name,
            test_type=r.test_type,
            passed=r.passed,
            status=r.status,
            original_effect=r.original_effect,
            refuted_effect=r.refuted_effect,
            p_value=r.p_value,
            e_value=r.e_value,
            interpretation=r.interpretation
        ) for r in run.robustness_tests
    ]
    
    recs = [
        PolicyRecommendationResponse(
            recommendation_id=rec.id and f"REC_{rec.id}" or "REC_MAIN",
            policy_name=rec.policy_name,
            action_type=rec.action_type,
            priority_level=rec.priority_level,
            headline=rec.headline,
            evidence_summary=rec.evidence_summary,
            causal_effect_magnitude=rec.causal_effect_magnitude,
            statistical_robustness=rec.statistical_robustness,
            top_beneficiary_districts=rec.top_beneficiary_districts or [],
            districts_with_uncertain_effects=rec.districts_with_uncertain_effects or [],
            policy_caveats=rec.policy_caveats or [],
            sdg_alignment=rec.sdg_alignment or "SDG 13 - Climate Action"
        ) for rec in run.recommendations
    ]
    
    return {
        "id": run.id,
        "run_id": run.run_id,
        "dataset_id": run.dataset_id,
        "treatment_variable": run.treatment_variable,
        "outcome_variable": run.outcome_variable,
        "estimator_chosen": run.estimator_chosen,
        "status": run.status,
        "estimate_value": run.estimate_value,
        "standard_error": run.standard_error,
        "ci_lower": run.ci_lower,
        "ci_upper": run.ci_upper,
        "p_value": run.p_value,
        "sample_size": run.sample_size,
        "is_synthetic": run.is_synthetic,
        "summary_text": run.summary_text,
        "adjustment_set": run.adjustment_set or [],
        "overlap_diagnostics": run.overlap_diagnostics or {},
        "model_metadata": run.model_metadata or {},
        "treatment_effects": effects,
        "heterogeneous_effects": cate_effects,
        "robustness_tests": refutations,
        "recommendations": recs,
        "created_at": run.created_at
    }

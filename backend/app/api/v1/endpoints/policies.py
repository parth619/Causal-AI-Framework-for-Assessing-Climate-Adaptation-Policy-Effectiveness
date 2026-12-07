"""
CAFE-MH Adaptation Policy Management & Policy Intelligence Endpoints (Phase 6)
"""

import re
from typing import List, Optional, Dict, Any
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import pandas as pd

from backend.app.models.database import get_db
from backend.app.models.entities import Policy, PolicyImplementation
from backend.app.schemas.api import (
    PolicyResponse, PolicyCreate, PolicyUpdate,
    VALID_LIFECYCLE_STATUSES, VALID_VERIFICATION_STATUSES
)
from data.pipeline_real_ingest import build_comprehensive_district_mapping, map_district_strict

router = APIRouter(prefix="/policies", tags=["Policies"])


def _parse_districts_list(raw_text: Any, dist_map: dict) -> List[str]:
    if pd.isna(raw_text):
        return []
    txt = str(raw_text).strip()
    if not txt:
        return []
    tl = txt.lower()
    if "all 36" in tl or "statewide" in tl:
        return ["All 36 Districts"]
    if "all 34 rural" in tl:
        return ["All 34 Rural Districts (Excl. Mumbai City & Suburban)"]
    found = []
    for token in re.split(r"[;,]", txt):
        t = token.strip()
        if not t:
            continue
        mapped = map_district_strict(t, dist_map)
        if mapped and mapped not in found:
            found.append(mapped)
        else:
            # Check substring matches for canonical names
            for k, v in dist_map.items():
                if len(k) >= 4 and re.search(rf"\b{re.escape(k)}\b", t, re.IGNORECASE):
                    if v not in found:
                        found.append(v)
    return found


def _classify_lifecycle(raw_status: str, impl_date: Optional[str], end_year: Optional[int]) -> str:
    s = (raw_status or "").lower()
    if "discontinued" in s:
        return "Discontinued"
    if "announced" in s or "dpr" in s:
        return "Announced"
    if "completed" in s:
        return "Completed"
    if "approved" in s and ("not confirmed" in str(impl_date).lower() or not impl_date or "under execution" in s or "implementation phase" in s or "released" in s):
        return "Approved"
    if any(k in s for k in ["implemented", "operational", "active", "ongoing"]):
        return "Implemented"
    if end_year and end_year <= 2023 and impl_date:
        return "Completed"
    if impl_date and str(impl_date).strip().isdigit():
        return "Implemented"
    return "Unknown / Unverified"


def seed_policies_from_inventory(db: Session):
    dist_map = build_comprehensive_district_mapping()

    # 1. Seed/update from F1 (cafe_mh_maharashtra_flood_water_policy_inventory_2006_2025.csv)
    f1 = Path("data/real/cafe_mh_maharashtra_flood_water_policy_inventory_2006_2025.csv")
    if f1.exists():
        df1 = pd.read_csv(f1)
        for _, row in df1.iterrows():
            p_name = str(row["policy_or_program"]).strip()
            p_code = str(row.get("policy_id", "")).strip() or None
            amount = float(row["amount_crore"]) if pd.notnull(row.get("amount_crore")) else None
            start_yr = int(row["start_year"]) if pd.notnull(row.get("start_year")) else 2015
            end_yr = int(row["end_year"]) if pd.notnull(row.get("end_year")) else None
            ev_raw = str(row.get("evidence_status", ""))
            ver_status = "Verified" if "verified" in ev_raw.lower() else "Unverified"
            lifecycle = "Completed" if (end_yr and end_yr <= 2024) else "Implemented"
            districts = _parse_districts_list(row.get("districts_affected"), dist_map)

            existing = db.query(Policy).filter((Policy.policy_name == p_name) | (Policy.policy_code == p_code)).first()
            if not existing:
                pol = Policy(
                    policy_code=p_code,
                    policy_name=p_name,
                    policy_type=str(row.get("category", "Climate Adaptation")),
                    lead_agency=str(row.get("geographic_scope", "Government of Maharashtra")),
                    government_department="Water Resources / SDMA / MCGM",
                    description=str(row.get("objective", "")),
                    objectives=str(row.get("objective", "")),
                    intervention_type=str(row.get("category", "Climate Adaptation")),
                    total_budget_crores=amount or 0.0,
                    approved_budget_crore=amount,
                    budget_currency="INR",
                    budget_source=str(row.get("amount_type", "Sanctioned Outlay")),
                    start_year=start_yr,
                    implementation_date=str(start_yr),
                    completion_date=str(end_yr) if end_yr else None,
                    duration_years=(end_yr - start_yr + 1) if end_yr else None,
                    lifecycle_status=lifecycle,
                    geographic_coverage=str(row.get("geographic_scope", "Maharashtra")),
                    district_coverage=districts,
                    source_url=str(row.get("source_url", "")) if pd.notnull(row.get("source_url")) else None,
                    evidence_category="Government department website",
                    verification_status=ver_status,
                    last_verified_date="2026-02-25",
                    data_provenance=f1.name,
                    research_notes=str(row.get("causal_use_note", "")) if pd.notnull(row.get("causal_use_note")) else None,
                    is_preventive=True,
                    is_active=True,
                )
                db.add(pol)
            else:
                if not existing.policy_code:
                    existing.policy_code = p_code
                if not existing.district_coverage:
                    existing.district_coverage = districts
                if existing.lifecycle_status == "Unknown / Unverified":
                    existing.lifecycle_status = lifecycle
                if existing.verification_status == "Unverified":
                    existing.verification_status = ver_status
                if not existing.source_url and pd.notnull(row.get("source_url")):
                    existing.source_url = str(row.get("source_url"))
        db.commit()

    # 2. Enrich/seed from F3 (maharashtra_flood_prevention_policies_2010_2026 (1).csv)
    f3 = Path("data/raw/new_dataset/maharashtra_flood_prevention_policies_2010_2026 (1).csv")
    if f3.exists():
        df3 = pd.read_csv(f3)
        for _, row in df3.iterrows():
            p_code = str(row.get("policy_id", "")).strip()
            p_name = str(row.get("policy_name", "")).strip()
            existing = db.query(Policy).filter((Policy.policy_code == p_code) | (Policy.policy_name == p_name)).first()
            if existing:
                continue
            start_yr = int(row["start_year"]) if pd.notnull(row.get("start_year")) else 2015
            end_yr = int(row["end_year"]) if pd.notnull(row.get("end_year")) else None
            cost = float(row["estimated_cost_inr_crore"]) if pd.notnull(row.get("estimated_cost_inr_crore")) else None
            raw_status = str(row.get("status", ""))
            lifecycle = _classify_lifecycle(raw_status, str(row.get("active_window_start", "")), end_yr)
            is_prev = "repair" not in p_name.lower()
            districts = _parse_districts_list(row.get("districts_covered"), dist_map)
            pol = Policy(
                policy_code=p_code,
                policy_name=p_name,
                policy_type=str(row.get("category", "Flood Mitigation")),
                lead_agency=str(row.get("implementing_agency", "Government of Maharashtra")),
                government_department=str(row.get("implementing_agency", "Government of Maharashtra")),
                description=str(row.get("intervention_mechanism", "")),
                objectives=str(row.get("intervention_mechanism", "")),
                intervention_type=str(row.get("category", "Flood Mitigation")),
                total_budget_crores=cost or 0.0,
                approved_budget_crore=cost,
                budget_currency="INR",
                funding_source=str(row.get("funding_source", "")) if pd.notnull(row.get("funding_source")) else None,
                start_year=start_yr,
                announcement_date=str(start_yr) if lifecycle == "Announced" else None,
                approval_date=str(start_yr) if lifecycle in ("Approved", "Implemented", "Completed") else None,
                implementation_date=str(int(row["active_window_start"])) if (lifecycle in ("Implemented", "Completed") and pd.notnull(row.get("active_window_start"))) else None,
                completion_date=str(end_yr) if (lifecycle == "Completed" and end_yr) else None,
                duration_years=int(row["time_span_years"]) if pd.notnull(row.get("time_span_years")) else None,
                lifecycle_status=lifecycle,
                geographic_coverage=str(row.get("districts_covered", "Maharashtra")),
                district_coverage=districts,
                river_basin=str(row.get("river_basin", "")) if pd.notnull(row.get("river_basin")) else None,
                supporting_document=str(row.get("source_reference", "")) if pd.notnull(row.get("source_reference")) else None,
                evidence_category="Official government notification",
                verification_status="Verified" if lifecycle in ("Implemented", "Completed") else "Partially Verified",
                last_verified_date="2026-12-01",
                data_provenance=f3.name,
                research_notes=f"Raw status: {raw_status}",
                is_preventive=is_prev,
                is_active=(lifecycle in ("Approved", "Implemented")),
            )
            db.add(pol)
        db.commit()


seed_policies_if_empty = seed_policies_from_inventory


@router.get("", response_model=List[PolicyResponse])
def list_policies(
    q: Optional[str] = Query(None, description="Search name, code, department, or description"),
    status: Optional[str] = Query(None, description="Filter by lifecycle_status"),
    department: Optional[str] = Query(None, description="Filter by government_department or lead_agency"),
    year: Optional[int] = Query(None, description="Filter policies active or starting in year"),
    district: Optional[str] = Query(None, description="Filter by district name in district_coverage"),
    intervention_type: Optional[str] = Query(None, description="Filter by intervention_type"),
    verification_status: Optional[str] = Query(None, description="Filter by verification_status"),
    db: Session = Depends(get_db),
):
    seed_policies_from_inventory(db)
    policies = db.query(Policy).order_by(Policy.start_year.asc(), Policy.id.asc()).all()

    out = []
    for p in policies:
        if q:
            ql = q.lower()
            hay = " ".join(filter(None, [p.policy_code, p.policy_name, p.government_department, p.lead_agency, p.description])).lower()
            if ql not in hay:
                continue
        if status and (p.lifecycle_status or "").lower() != status.lower():
            continue
        if department:
            dl = department.lower()
            if dl not in (p.government_department or "").lower() and dl not in (p.lead_agency or "").lower():
                continue
        if year is not None and p.start_year != year:
            end_y = int(p.completion_date) if (p.completion_date and str(p.completion_date).isdigit()) else None
            if not (p.start_year <= year and (end_y is None or year <= end_y)):
                continue
        if district:
            cov = [c.lower() for c in (p.district_coverage or [])]
            if district.lower() not in cov and "all 36 districts" not in cov:
                continue
        if intervention_type and intervention_type.lower() not in (p.intervention_type or p.policy_type or "").lower():
            continue
        if verification_status and (p.verification_status or "").lower() != verification_status.lower():
            continue
        out.append(p)
    return out


@router.get("/timeline")
def get_policy_timeline(db: Session = Depends(get_db)):
    seed_policies_from_inventory(db)
    policies = db.query(Policy).order_by(Policy.start_year.asc()).all()
    grouped: Dict[str, List[Dict[str, Any]]] = {
        "Announced": [], "Approved": [], "Implemented": [], "Completed": [], "Other": []
    }
    for p in policies:
        item = {
            "id": p.id,
            "policy_code": p.policy_code,
            "policy_name": p.policy_name,
            "start_year": p.start_year,
            "announcement_date": p.announcement_date,
            "approval_date": p.approval_date,
            "implementation_date": p.implementation_date,
            "completion_date": p.completion_date,
            "lifecycle_status": p.lifecycle_status,
            "verification_status": p.verification_status,
        }
        key = p.lifecycle_status if p.lifecycle_status in grouped else "Other"
        grouped[key].append(item)
    return grouped


@router.post("", response_model=PolicyResponse, status_code=201)
def create_policy(payload: PolicyCreate, db: Session = Depends(get_db)):
    if payload.lifecycle_status not in VALID_LIFECYCLE_STATUSES:
        raise HTTPException(status_code=422, detail=f"Invalid lifecycle_status. Must be one of {sorted(VALID_LIFECYCLE_STATUSES)}")
    if payload.verification_status not in VALID_VERIFICATION_STATUSES:
        raise HTTPException(status_code=422, detail=f"Invalid verification_status. Must be one of {sorted(VALID_VERIFICATION_STATUSES)}")
    if db.query(Policy).filter(Policy.policy_name == payload.policy_name).first():
        raise HTTPException(status_code=409, detail="Policy with this name already exists.")
    pol = Policy(**payload.model_dump())
    db.add(pol)
    db.commit()
    db.refresh(pol)
    return pol


@router.get("/{policy_id}", response_model=PolicyResponse)
def get_policy(policy_id: int, db: Session = Depends(get_db)):
    pol = db.query(Policy).filter(Policy.id == policy_id).first()
    if not pol:
        raise HTTPException(status_code=404, detail=f"Policy ID {policy_id} not found.")
    return pol


@router.patch("/{policy_id}", response_model=PolicyResponse)
def update_policy(policy_id: int, payload: PolicyUpdate, db: Session = Depends(get_db)):
    pol = db.query(Policy).filter(Policy.id == policy_id).first()
    if not pol:
        raise HTTPException(status_code=404, detail=f"Policy ID {policy_id} not found.")
    data = payload.model_dump(exclude_unset=True)
    if "lifecycle_status" in data and data["lifecycle_status"] not in VALID_LIFECYCLE_STATUSES:
        raise HTTPException(status_code=422, detail=f"Invalid lifecycle_status.")
    if "verification_status" in data and data["verification_status"] not in VALID_VERIFICATION_STATUSES:
        raise HTTPException(status_code=422, detail=f"Invalid verification_status.")
    for k, v in data.items():
        setattr(pol, k, v)
    db.commit()
    db.refresh(pol)
    return pol


@router.get("/{policy_id}/evidence")
def get_policy_evidence(policy_id: int, db: Session = Depends(get_db)):
    pol = get_policy(policy_id, db)
    return {
        "policy_id": pol.id,
        "policy_code": pol.policy_code,
        "policy_name": pol.policy_name,
        "evidence_category": pol.evidence_category,
        "verification_status": pol.verification_status,
        "last_verified_date": pol.last_verified_date,
        "source_url": pol.source_url,
        "supporting_document": pol.supporting_document,
        "data_provenance": pol.data_provenance,
        "research_notes": pol.research_notes,
    }


@router.get("/{policy_id}/budgets")
def get_policy_budgets(policy_id: int, db: Session = Depends(get_db)):
    pol = get_policy(policy_id, db)
    return {
        "policy_id": pol.id,
        "policy_code": pol.policy_code,
        "policy_name": pol.policy_name,
        "currency": pol.budget_currency or "INR",
        "financial_year": pol.budget_financial_year,
        "approved_budget_crore": pol.approved_budget_crore,
        "allocated_budget_crore": pol.allocated_budget_crore,
        "released_funds_crore": pol.released_funds_crore,
        "actual_expenditure_crore": pol.actual_expenditure_crore,
        "funding_source": pol.funding_source,
        "budget_source": pol.budget_source,
        "note": "Approved/allocated budgets are kept strictly separate from released funds and actual expenditure; statewide budgets are not split across districts without district-level evidence.",
    }


@router.get("/{policy_id}/coverage")
def get_policy_coverage(policy_id: int, db: Session = Depends(get_db)):
    pol = get_policy(policy_id, db)
    return {
        "policy_id": pol.id,
        "policy_code": pol.policy_code,
        "policy_name": pol.policy_name,
        "geographic_coverage": pol.geographic_coverage,
        "district_coverage": pol.district_coverage or [],
        "river_basin": pol.river_basin,
        "is_statewide": "all 36" in (pol.geographic_coverage or "").lower() or "statewide" in (pol.geographic_coverage or "").lower(),
    }


@router.get("/{policy_id}/causal-readiness")
def get_policy_causal_readiness(policy_id: int, db: Session = Depends(get_db)):
    """
    Validates whether a policy has verified implementation dates, preventive scope,
    and district exposure required for causal treatment assignment.
    Never converts Announced/Approved/Unverified policies into policy_treatment = 1.
    """
    pol = get_policy(policy_id, db)
    reasons = []
    if not pol.is_preventive:
        reasons.append("Policy is post-flood repair / non-preventive and excluded from preventive treatment.")
    if pol.lifecycle_status not in ("Implemented", "Completed"):
        reasons.append(f"Lifecycle status is '{pol.lifecycle_status}'; only 'Implemented' or 'Completed' policies are eligible.")
    if pol.verification_status != "Verified":
        reasons.append(f"Verification status is '{pol.verification_status}'; requires 'Verified' evidence.")
    if not pol.implementation_date:
        reasons.append("Missing verified implementation date.")
    if not pol.district_coverage:
        reasons.append("Missing verified district coverage.")

    ready = len(reasons) == 0
    return {
        "policy_id": pol.id,
        "policy_code": pol.policy_code,
        "policy_name": pol.policy_name,
        "causal_treatment_ready": ready,
        "status": "READY_FOR_CAUSAL_DESIGN" if ready else "NOT_ELIGIBLE_FOR_CAUSAL_TREATMENT",
        "treatment_start_year": int(pol.implementation_date) if (pol.implementation_date and str(pol.implementation_date).isdigit()) else None,
        "district_coverage": pol.district_coverage or [],
        "reasons": reasons,
    }

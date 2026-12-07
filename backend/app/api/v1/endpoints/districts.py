"""
CAFE-MH District Registry & GeoJSON Endpoints
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import pandas as pd
import numpy as np

from backend.app.models.database import get_db
from backend.app.models.entities import District, Policy
from backend.app.schemas.api import DistrictResponse
from backend.app.api.v1.endpoints.policies import seed_policies_from_inventory
from data.build_maharashtra_districts import DISTRICTS_DATA, generate_districts_geojson

router = APIRouter(prefix="/districts", tags=["Districts & GIS"])

def seed_districts_if_empty(db: Session):
    count = db.query(District).count()
    if count < 36:
        for d in DISTRICTS_DATA:
            existing = db.query(District).filter(District.district_id == d["district_id"]).first()
            if not existing:
                dist = District(
                    district_id=d["district_id"],
                    district_name=d["district_name"],
                    division=d["division"],
                    lgd_code=d["lgd_code"],
                    census_code_2011=d["census_code_2011"],
                    area_sq_km=d["area_sq_km"],
                    mean_elevation_m=d["mean_elevation_m"],
                    coastal=d["coastal"],
                    coastal_distance_km=d["coastal_distance_km"],
                    river_basin=d["river_basin"],
                    historical_flood_risk=d["historical_flood_risk"],
                    center_lat=d["center_lat"],
                    center_lon=d["center_lon"],
                    baseline_rainfall_mm=d["baseline_rainfall_mm"]
                )
                db.add(dist)
        db.commit()

@router.get("", response_model=List[DistrictResponse])
def list_districts(db: Session = Depends(get_db)):
    seed_districts_if_empty(db)
    districts = db.query(District).order_by(District.district_name).all()
    return districts

@router.get("/geojson")
def get_maharashtra_geojson():
    geojson_path = Path("data/geojson/maharashtra_districts.json")
    if not geojson_path.exists():
        geojson_data = generate_districts_geojson()
        geojson_path.parent.mkdir(parents=True, exist_ok=True)
        with open(geojson_path, "w", encoding="utf-8") as f:
            json.dump(geojson_data, f, indent=2)
        return geojson_data
        
    with open(geojson_path, "r", encoding="utf-8") as f:
        return json.load(f)


@router.get("/map-layers")
def get_map_layers(year: Optional[int] = 2021, db: Session = Depends(get_db)):
    """
    Returns verified district-level data for all 7 map layers from maharashtra_analytical_panel_v2.csv
    and the Phase 6 policy registry. Preserves None/null for missing values (never converts to 0).
    """
    seed_districts_if_empty(db)
    seed_policies_from_inventory(db)

    districts = db.query(District).order_by(District.district_name).all()
    policies = db.query(Policy).all()

    v2_path = Path("data/processed/maharashtra_analytical_panel_v2.csv")
    df_v2 = pd.read_csv(v2_path) if v2_path.exists() else pd.DataFrame()

    def _clean_val(val):
        if val is None or pd.isna(val):
            return None
        return round(float(val), 3)

    # Filter panel for requested year
    df_yr = df_v2[df_v2["year"] == year].copy() if (not df_v2.empty and year is not None) else pd.DataFrame()
    yr_by_id = {}
    if not df_yr.empty:
        for _, r in df_yr.iterrows():
            yr_by_id[str(r["district_id"])] = r

    # Static flooded area lookup (not year-dependent)
    fa_by_id = {}
    if not df_v2.empty and "corrected_pct_flooded_area" in df_v2.columns:
        fa_df = df_v2[["district_id", "corrected_pct_flooded_area"]].dropna().drop_duplicates("district_id")
        for _, r in fa_df.iterrows():
            fa_by_id[str(r["district_id"])] = _clean_val(r["corrected_pct_flooded_area"])

    district_items = []
    for d in districts:
        row = yr_by_id.get(d.district_id)

        # Match Phase 6 policies covering this district
        impl_policies = []
        planned_policies = []
        for p in policies:
            cov = [c.lower() for c in (p.district_coverage or [])]
            is_statewide = "all 36 districts" in cov
            is_rural_34 = "all 34 rural districts" in " ".join(cov) and d.district_id not in ("MH_MUM", "MH_MSU")
            if d.district_name.lower() in cov or is_statewide or is_rural_34:
                p_info = {
                    "id": p.id,
                    "policy_code": p.policy_code,
                    "policy_name": p.policy_name,
                    "lifecycle_status": p.lifecycle_status,
                    "verification_status": p.verification_status,
                    "department": p.government_department or p.lead_agency,
                    "intervention_type": p.intervention_type or p.policy_type,
                    "implementation_date": p.implementation_date,
                    "completion_date": p.completion_date,
                    "is_statewide": is_statewide or is_rural_34,
                }
                if p.lifecycle_status in ("Implemented", "Completed") and p.verification_status == "Verified":
                    impl_policies.append(p_info)
                elif p.lifecycle_status in ("Approved", "Announced"):
                    planned_policies.append(p_info)

        district_items.append({
            "district_id": d.district_id,
            "district_name": d.district_name,
            "division": d.division,
            "year": year,
            "wris_actual_rainfall_mm": _clean_val(row.get("wris_actual_rainfall_mm")) if row is not None else None,
            "groundwater_level_m": _clean_val(row.get("groundwater_level_m")) if row is not None else None,
            "river_discharge_mean_m3s_v2": _clean_val(row.get("river_discharge_mean_m3s_v2")) if row is not None else None,
            "corrected_pct_flooded_area": fa_by_id.get(d.district_id),
            "flood_damage_crore": None,  # 0/720 verified values in v2.0.0
            "historical_flood_risk": d.historical_flood_risk,
            "verified_implemented_policy_count": len(impl_policies),
            "approved_announced_policy_count": len(planned_policies),
            "verified_policies": impl_policies,
            "planned_policies": planned_policies,
        })

    layers_metadata = {
        "rainfall": {
            "label": "Rainfall (WRIS Observed)",
            "unit": "mm",
            "year_range": [2011, 2021],
            "is_static": False,
            "status": "AVAILABLE",
            "source": "India-WRIS Monthly Rainfall (2011-2021, 34/36 districts)",
            "data_type": "Observed",
        },
        "groundwater": {
            "label": "Groundwater Level (WRIS Observed)",
            "unit": "m (bgl)",
            "year_range": [2007, 2021],
            "is_static": False,
            "status": "AVAILABLE",
            "source": "India-WRIS Monthly Groundwater (2007-2021, 34/36 districts)",
            "data_type": "Observed",
        },
        "river_discharge": {
            "label": "River Discharge (WRD/CWC Observed)",
            "unit": "m3/s",
            "year_range": [2016, 2025],
            "is_static": False,
            "status": "AVAILABLE_SPARSE",
            "source": "WRD/CWC Daily River Discharge (2016-2025, 19/36 districts)",
            "data_type": "Observed",
        },
        "flooded_area": {
            "label": "Flooded Area (Static Remote-Sensing Baseline)",
            "unit": "%",
            "year_range": None,
            "is_static": True,
            "status": "AVAILABLE_STATIC",
            "source": "District_FloodedArea.csv (Static baseline, 36/36 districts; not year-dependent)",
            "data_type": "Observed (Static)",
        },
        "flood_damage": {
            "label": "Flood Damage",
            "unit": "units",
            "year_range": None,
            "is_static": False,
            "status": "DATA NOT AVAILABLE",
            "source": "Analytical Panel v2.0.0 (0/720 verified observations)",
            "data_type": "Unavailable",
        },
        "policy_coverage": {
            "label": "Verified Policy Coverage (Implemented & Completed)",
            "unit": "Policies",
            "year_range": [2007, 2026],
            "is_static": False,
            "status": "AVAILABLE",
            "source": "Phase 6 Policy Registry (Verified Implemented/Completed separated from Approved/Announced)",
            "data_type": "Verified Registry",
        },
        "vulnerability": {
            "label": "Historical Flood Risk (Qualitative Curated Baseline)",
            "unit": "Category",
            "year_range": None,
            "is_static": True,
            "status": "QUALITATIVE_BASELINE",
            "source": "DISTRICTS_DATA metadata (Curated qualitative category; NOT quantitative DFSI)",
            "data_type": "Qualitative Metadata",
        },
    }

    return {
        "selected_year": year,
        "district_count": len(district_items),
        "layers_metadata": layers_metadata,
        "districts": district_items,
    }


@router.get("/{district_id}", response_model=DistrictResponse)
def get_district(district_id: str, db: Session = Depends(get_db)):
    seed_districts_if_empty(db)
    dist = db.query(District).filter(
        (District.district_id == district_id) | (District.district_name == district_id)
    ).first()
    if not dist:
        raise HTTPException(status_code=404, detail=f"District '{district_id}' not found.")
    return dist

@router.get("/{district_id}/timeseries")
def get_district_timeseries(district_id: str, is_demo_mode: bool = False, db: Session = Depends(get_db)):
    """
    Returns annual observation time series for a district from the master panel.
    """
    panel_path = Path("data/real/cafe_mh_synthetic_complete_district_year_panel_2006_2025.csv" if is_demo_mode else "data/processed/master_district_year_panel.csv")
    if not panel_path.exists():
        panel_path = Path("data/processed/maharashtra_flood_panel_real_observed.csv")
    if not panel_path.exists():
        raise HTTPException(status_code=404, detail="Master panel file not found.")
        
    df = pd.read_csv(panel_path)
    
    # Filter by district_id or district_name
    match = df[(df.get("district_id") == district_id) | (df.get("district_name") == district_id) | (df.get("district") == district_id)]
    if match.empty:
        # Try matching by name
        dist_rec = db.query(District).filter((District.district_id == district_id) | (District.district_name == district_id)).first()
        if dist_rec:
            match = df[(df.get("district_name") == dist_rec.district_name) | (df.get("district") == dist_rec.district_name)]
            
    if match.empty:
        raise HTTPException(status_code=404, detail=f"No time series records found for district '{district_id}'.")
        
    records = match.sort_values("year").replace({np.nan: None}).to_dict(orient="records")
    return {
        "district_id": district_id,
        "district_name": records[0].get("district_name") or records[0].get("district") or district_id,
        "observations_count": len(records),
        "timeline": records
    }

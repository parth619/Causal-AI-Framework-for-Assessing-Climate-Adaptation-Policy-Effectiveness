"""
CAFE-MH Dataset Management, Upload, Processing & Pre-Analysis Data Quality Endpoints
"""

import os
import shutil
import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session

from backend.app.models.database import get_db
from backend.app.models.entities import Dataset
from backend.app.schemas.api import DatasetResponse, DataQualityResponse
from data.quality import DataQualityValidator
from data.provenance import AUTHORITATIVE_CATALOG

router = APIRouter(prefix="/datasets", tags=["Datasets & Provenance"])

REAL_DIR = Path("data/real")
PROCESSED_DIR = Path("data/processed")
METADATA_DIR = Path("data/metadata")

VARIABLE_METADATA: Dict[str, Dict[str, str]] = {
    "annual_rainfall_mm": {"type": "Numeric", "role": "Climate Indicator", "source": "IMD / WRIS Observed"},
    "monsoon_rainfall_mm": {"type": "Numeric", "role": "Potential Confounder", "source": "IMD / WRIS Observed"},
    "rainfall_anomaly_pct": {"type": "Numeric", "role": "Potential Confounder", "source": "IMD Historical Baseline"},
    "extreme_rainfall_events": {"type": "Numeric", "role": "Climate / Flood Risk", "source": "WRIS Telemetry (>=64.5mm)"},
    "very_extreme_rainfall_events": {"type": "Numeric", "role": "Extreme Climate Shock", "source": "WRIS Telemetry (>=115.6mm)"},
    "max_24h_rainfall_mm": {"type": "Numeric", "role": "Peak Climate Indicator", "source": "WRIS Telemetry"},
    "river_discharge_mean_m3_s": {"type": "Numeric", "role": "Hydrological Flow", "source": "CWC Daily Discharge"},
    "river_discharge_max_m3_s": {"type": "Numeric", "role": "Peak Flood Discharge", "source": "CWC Daily Discharge"},
    "river_stage_mean_m": {"type": "Numeric", "role": "River Water Level", "source": "WRD River Gauge"},
    "minor_irrigation_command_ha": {"type": "Numeric", "role": "Infrastructure Covariate", "source": "DES Table 5.23"},
    "irrigation_infrastructure_high": {"type": "Binary", "role": "Infrastructure Indicator", "source": "DES Table 5.23"},
    "gross_cropped_area_ha": {"type": "Numeric", "role": "Agricultural Exposure", "source": "DES Table 5.16"},
    "electric_pumps_count": {"type": "Numeric", "role": "Agricultural Infrastructure", "source": "DES Table 5.16"},
    "watershed_villages_count": {"type": "Numeric", "role": "Watershed Capacity", "source": "DES Table 5.23A"},
    "area_sq_km": {"type": "Numeric", "role": "Geographic Covariate", "source": "Census / DES"},
    "mean_elevation_m": {"type": "Numeric", "role": "Topographic Confounder", "source": "SRTM Elevation"},
    "coastal": {"type": "Binary", "role": "Geographic Confounder", "source": "Konkan Division"},
    "coastal_distance_km": {"type": "Numeric", "role": "Geographic Covariate", "source": "GIS Distance"},
    "historical_flood_risk": {"type": "Categorical", "role": "Vulnerability Index", "source": "SDMA Baseline"},
    "policy_treatment": {"type": "Binary", "role": "Policy Treatment", "source": "Maharashtra Policy Inventory"},
    "policy_intensity": {"type": "Numeric", "role": "Policy Intensity Index", "source": "Outlay / Target Coverage"},
    "policy_expenditure_crore": {"type": "Numeric", "role": "Policy Investment (units)", "source": "Scheme Budget Allocation"},
    "policy_count": {"type": "Numeric", "role": "Policy Program Count", "source": "Active Schemes in District-Year"},
    "jalyukta_shivar_active": {"type": "Binary", "role": "Scheme Indicator", "source": "Jalyukta Shivar Abhiyan"},
    "atal_bhujal_active": {"type": "Binary", "role": "Scheme Indicator", "source": "Atal Bhujal Yojana"},
    "pmksy_wdc2_active": {"type": "Binary", "role": "Scheme Indicator", "source": "PMKSY Watershed Development 2.0"},
    "disaster_mitigation_active": {"type": "Binary", "role": "Scheme Indicator", "source": "Statewide Disaster Mitigation"},
    "namami_chandrabhaga_active": {"type": "Binary", "role": "Scheme Indicator", "source": "Namami Chandrabhaga Abhiyan"},
    "mumbai_stormwater_active": {"type": "Binary", "role": "Scheme Indicator", "source": "BRIMSTOWAD / Mumbai SWD"},
    "flood_damage_crore": {"type": "Numeric", "role": "Flood Outcome", "source": "Disaster Damage Record"},
    "flood_damage": {"type": "Numeric", "role": "Flood Outcome", "source": "Synthetic Calibration"},
    "crop_loss_crore": {"type": "Numeric", "role": "Agricultural Outcome", "source": "Crop Damage Assessment"},
    "households_affected": {"type": "Numeric", "role": "Socioeconomic Impact", "source": "Disaster Relief Record"},
    "flood_events": {"type": "Numeric", "role": "Flood Event Count", "source": "Disaster Inundation Log"}
}

def seed_datasets_if_empty(db: Session):
    for rec in AUTHORITATIVE_CATALOG:
        existing = db.query(Dataset).filter(Dataset.dataset_id == rec.dataset_id).first()
        rc = 0
        if Path(rec.file_path).exists():
            try:
                df = pd.read_csv(rec.file_path) if rec.file_path.endswith('.csv') else None
                rc = len(df) if df is not None else 0
            except Exception:
                pass
                
        if not existing:
            ds = Dataset(
                dataset_id=rec.dataset_id,
                dataset_name=rec.dataset_name,
                category=rec.category,
                publisher=rec.publisher,
                official_source=rec.official_source,
                source_url=rec.source_url,
                license=rec.license,
                temporal_coverage=rec.temporal_coverage,
                geographic_coverage=rec.geographic_coverage,
                resolution=rec.resolution,
                file_format=rec.file_format,
                file_path=rec.file_path,
                file_hash_sha256=rec.file_hash_sha256,
                row_count=rc,
                is_synthetic=rec.is_synthetic,
                synthetic_label=rec.synthetic_label,
                description=rec.notes
            )
            db.add(ds)
        else:
            existing.row_count = rc
            existing.file_path = rec.file_path
    db.commit()

from sqlalchemy import case

@router.get("", response_model=List[DatasetResponse])
def list_datasets(db: Session = Depends(get_db)):
    seed_datasets_if_empty(db)
    datasets = db.query(Dataset).order_by(
        case((Dataset.category == 'MASTER_PANEL', 0), else_=1),
        Dataset.is_synthetic.asc(),
        Dataset.id.asc()
    ).all()
    return datasets

@router.get("/real_inventory")
@router.get("/inventory")
def get_real_data_inventory():
    """Returns the dynamic inventory of all datasets in data/real/."""
    inv_path = METADATA_DIR / "real_data_inventory.csv"
    if not inv_path.exists():
        from data.pipeline_real_ingest import step7_generate_dataset_inventory
        df = step7_generate_dataset_inventory()
    else:
        df = pd.read_csv(inv_path)
    return df.to_dict(orient="records")

@router.get("/district_mapping")
def get_district_mapping():
    """Returns the canonical 36 Maharashtra district spelling mapping."""
    map_path = METADATA_DIR / "district_mapping.csv"
    if not map_path.exists():
        from data.pipeline_real_ingest import build_comprehensive_district_mapping
        build_comprehensive_district_mapping()
    df = pd.read_csv(map_path)
    return df.to_dict(orient="records")

@router.post("/upload")
async def upload_dataset(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Accepts new dataset uploads (CSV, XLS, XLSX) into data/real/,
    and triggers processing.
    """
    REAL_DIR.mkdir(parents=True, exist_ok=True)
    file_path = REAL_DIR / file.filename
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Re-run pipeline to incorporate uploaded dataset
    from data.pipeline_real_ingest import (
        step1_create_immutable_raw_copies, build_comprehensive_district_mapping,
        step2_process_rainfall_telemetry, step3_process_river_discharge_and_levels,
        step4_process_dsa_tables, step5_process_policy_inventory,
        step6_construct_master_panel, step7_generate_dataset_inventory
    )
    step1_create_immutable_raw_copies()
    dist_map = build_comprehensive_district_mapping()
    step2_process_rainfall_telemetry(dist_map)
    step3_process_river_discharge_and_levels(dist_map)
    step4_process_dsa_tables(dist_map)
    step5_process_policy_inventory(dist_map)
    step6_construct_master_panel()
    step7_generate_dataset_inventory()
    
    seed_datasets_if_empty(db)
    
    return {
        "status": "SUCCESS",
        "message": f"Dataset '{file.filename}' uploaded and processed through the analytical pipeline.",
        "filename": file.filename,
        "size_bytes": os.path.getsize(file_path)
    }

@router.post("/process")
def process_data_pipeline(db: Session = Depends(get_db)):
    """
    Triggers complete real-data ingestion pipeline on demand.
    """
    from data.pipeline_real_ingest import (
        step1_create_immutable_raw_copies, build_comprehensive_district_mapping,
        step2_process_rainfall_telemetry, step3_process_river_discharge_and_levels,
        step4_process_dsa_tables, step5_process_policy_inventory,
        step6_construct_master_panel, step7_generate_dataset_inventory
    )
    step1_create_immutable_raw_copies()
    dist_map = build_comprehensive_district_mapping()
    step2_process_rainfall_telemetry(dist_map)
    step3_process_river_discharge_and_levels(dist_map)
    step4_process_dsa_tables(dist_map)
    step5_process_policy_inventory(dist_map)
    panel = step6_construct_master_panel()
    inv = step7_generate_dataset_inventory()
    seed_datasets_if_empty(db)
    
    return {
        "status": "SUCCESS",
        "message": "Real data ingestion pipeline finished successfully.",
        "master_panel_rows": len(panel),
        "districts_count": int(panel["district_name"].nunique()),
        "years_covered": f"{panel['year'].min()} - {panel['year'].max()}",
        "columns_generated": list(panel.columns)
    }

@router.get("/{dataset_id}", response_model=DatasetResponse)
def get_dataset(dataset_id: int, db: Session = Depends(get_db)):
    ds = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not ds:
        raise HTTPException(status_code=404, detail=f"Dataset ID {dataset_id} not found.")
    return ds

@router.get("/{dataset_id}/variables")
def get_dataset_variables(dataset_id: int, db: Session = Depends(get_db)):
    """Returns dynamically inspected variables for a dataset along with inferred roles."""
    ds = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not ds:
        raise HTTPException(status_code=404, detail=f"Dataset ID {dataset_id} not found.")
    
    p = Path(ds.file_path)
    if not p.exists():
        raise HTTPException(status_code=404, detail=f"File {ds.file_path} not found.")
        
    df = pd.read_csv(ds.file_path)
    variables = []
    
    excluded = ["district_id", "district_name", "division", "year", "data_tier", "rainfall_source", "center_lat", "center_lon", "synthetic_note", "source_basis", "data_status"]
    
    for col in df.columns:
        if col in excluded:
            continue
        s = df[col]
        meta = VARIABLE_METADATA.get(col, {
            "type": "Numeric" if pd.api.types.is_numeric_dtype(s) else "Categorical",
            "role": "Covariate",
            "source": "Analytical Panel"
        })
        
        unique_cnt = int(s.nunique(dropna=True))
        is_binary = unique_cnt == 2 or ("active" in col or "treatment" in col or "coastal" in col or "infrastructure_high" in col)
        
        is_treatment = is_binary or ("treatment" in col or "policy" in col or "intensity" in col or "spend" in col or "active" in col or "infrastructure" in col)
        is_outcome = pd.api.types.is_numeric_dtype(s) and ("damage" in col or "loss" in col or "affected" in col or "rainfall" in col or "discharge" in col or "events" in col or "stage" in col)
        
        variables.append({
            "name": col,
            "data_type": "Binary" if is_binary else meta["type"],
            "role": meta["role"],
            "source": meta["source"],
            "unique_values": unique_cnt,
            "missing_pct": float(round(s.isna().mean() * 100.0, 2)),
            "is_treatment_candidate": bool(is_treatment),
            "is_outcome_candidate": bool(is_outcome)
        })
        
    has_genuine_policy = any("policy_treatment" in col or "policy_intensity" in col or "irrigation_infrastructure_high" in col for col in df.columns)
    has_genuine_outcome = any("max_24h_rainfall_mm" in col or "extreme_rainfall_events" in col or "flood_damage" in col or "crop_loss" in col for col in df.columns)
    
    return {
        "dataset_id": ds.id,
        "dataset_name": ds.dataset_name,
        "is_synthetic": ds.is_synthetic,
        "total_rows": len(df),
        "district_count": int(df["district_id"].nunique()) if "district_id" in df.columns else (int(df["district"].nunique()) if "district" in df.columns else 0),
        "year_min": int(df["year"].min()) if "year" in df.columns else None,
        "year_max": int(df["year"].max()) if "year" in df.columns else None,
        "has_district_year": ("district_id" in df.columns or "district" in df.columns) and "year" in df.columns,
        "has_genuine_policy_treatment": has_genuine_policy,
        "has_genuine_flood_outcome": has_genuine_outcome,
        "is_causal_ready": (has_genuine_policy and has_genuine_outcome) or ds.is_synthetic,
        "variables": variables
    }

@router.get("/{dataset_id}/quality", response_model=DataQualityResponse)
def get_dataset_quality(dataset_id: int, db: Session = Depends(get_db)):
    ds = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not ds:
        raise HTTPException(status_code=404, detail=f"Dataset ID {dataset_id} not found.")
        
    p = Path(ds.file_path)
    if not p.exists():
        raise HTTPException(status_code=404, detail=f"File {ds.file_path} not found.")
        
    df = pd.read_csv(ds.file_path) if ds.file_path.endswith('.csv') else None
    if df is None:
        raise HTTPException(status_code=400, detail="Quality audit only supported for CSV panels.")
    report = DataQualityValidator.audit_dataset(df)
    return report.model_dump()

@router.get("/{dataset_id}/preview")
def preview_dataset(dataset_id: int, limit: int = 20, db: Session = Depends(get_db)):
    ds = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not ds:
        raise HTTPException(status_code=404, detail=f"Dataset ID {dataset_id} not found.")
    p = Path(ds.file_path)
    if not p.exists():
        raise HTTPException(status_code=404, detail=f"File {ds.file_path} not found.")
    df = pd.read_csv(ds.file_path)
    return {
        "dataset_name": ds.dataset_name,
        "total_rows": len(df),
        "columns": list(df.columns),
        "data": df.head(limit).replace({np.nan: None}).to_dict(orient="records")
    }

"""
Tests for CAFE-MH Real Data Ingestion, District Standardization, and Metadata Provenance
"""

import pytest
import pandas as pd
from pathlib import Path
from data.build_maharashtra_districts import DISTRICTS_DATA
from data.provenance import AUTHORITATIVE_CATALOG

def test_canonical_districts_count():
    assert len(DISTRICTS_DATA) == 36
    d_ids = [d["district_id"] for d in DISTRICTS_DATA]
    assert len(set(d_ids)) == 36

def test_real_data_inventory_exists():
    inv_path = Path("data/metadata/real_data_inventory.csv")
    assert inv_path.exists(), "real_data_inventory.csv must exist"
    df = pd.read_csv(inv_path)
    assert len(df) >= 13, "Must document at least 13 datasets"
    assert "dataset_name" in df.columns
    assert "source" in df.columns
    assert "processing_status" in df.columns

def test_district_mapping_coverage():
    map_path = Path("data/metadata/district_mapping.csv")
    assert map_path.exists(), "district_mapping.csv must exist"
    df = pd.read_csv(map_path)
    assert len(df) > 0
    # No unmapped districts
    unmapped = df[df["canonical_district_name"] == "UNMAPPED"]
    assert len(unmapped) == 0, f"Found unmapped district entries: {unmapped}"

def test_immutable_raw_copies():
    raw_dir = Path("data/raw")
    assert raw_dir.exists()
    raw_files = list(raw_dir.glob("*.*"))
    assert len(raw_files) >= 13, f"Expected at least 13 immutable raw files, found {len(raw_files)}"

def test_real_processed_panel():
    panel_path = Path("data/processed/maharashtra_flood_panel_real_observed.csv")
    assert panel_path.exists(), "Master real observed panel must exist"
    df = pd.read_csv(panel_path)
    assert len(df) in [504, 720], "Expected 36 districts * 14 or 20 years = 504 or 720 rows"
    assert df["district_id"].nunique() == 36
    assert "annual_rainfall_mm" in df.columns
    assert "monsoon_rainfall_mm" in df.columns
    assert "extreme_rainfall_events" in df.columns

def test_provenance_catalog_separation():
    real_entries = [r for r in AUTHORITATIVE_CATALOG if not r.is_synthetic]
    synth_entries = [r for r in AUTHORITATIVE_CATALOG if r.is_synthetic]
    assert len(real_entries) > 0, "Must have real empirical provenance records"
    assert len(synth_entries) > 0, "Must have synthetic demo provenance records"
    for s in synth_entries:
        assert s.synthetic_label is not None, "Synthetic entries must have explicit warning labels"


def test_analytical_panel_v2_integrity():
    v2_path = Path("data/processed/maharashtra_analytical_panel_v2.csv")
    assert v2_path.exists(), "maharashtra_analytical_panel_v2.csv must exist"
    df = pd.read_csv(v2_path)
    assert len(df) == 720, "Expected 36 districts x 20 years = 720 rows"
    assert df["district_id"].nunique() == 36
    assert "Mumbai City" in set(df["district_name"])
    assert "Mumbai Suburban" in set(df["district_name"])
    assert df["dataset_version"].unique().tolist() == ["2.0.0"]
    # No fabricated flood_damage_crore in v2
    assert df["flood_damage_crore"].isna().all(), "v2 must not fabricate flood_damage_crore"
    # No duplicate district-year pairs
    assert df.duplicated(subset=["district_id", "year"]).sum() == 0


def test_data_quality_validator_v2_and_units():
    from data.quality import DataQualityValidator
    v2_path = Path("data/processed/maharashtra_analytical_panel_v2.csv")
    df = pd.read_csv(v2_path)
    rep = DataQualityValidator.audit_dataset(df, outcome_col="flood_damage_crore")
    assert rep.mumbai_separated is True
    assert rep.duplicate_records_count == 0
    assert rep.unit_validation_flags == {}
    assert rep.readiness_status == "DATA NOT READY"


def test_integration_log_and_strict_mapping():
    from data.pipeline_real_ingest import build_comprehensive_district_mapping, map_district_strict
    log_path = Path("data/metadata/data_integration_log.csv")
    assert log_path.exists()
    log_df = pd.read_csv(log_path)
    assert len(log_df) >= 16
    assert "REJECTED_DUPLICATE" in set(log_df["action"])
    assert "REJECTED_FORMULAIC_CATE" in set(log_df["action"])

    dm = build_comprehensive_district_mapping()
    assert map_district_strict("Mumbai", dm) == "Mumbai City"
    assert map_district_strict("Mumbai Suburban", dm) == "Mumbai Suburban"
    assert map_district_strict("Ahmadnagar", dm) == "Ahilyanagar"
    assert map_district_strict("Unknown_Ambiguous_Place", dm) is None


def test_river_discharge_v2_temporal_correction():
    riv_path = Path("data/interim/district_yearly_river_discharge_v2.csv")
    assert riv_path.exists()
    df = pd.read_csv(riv_path)
    assert int(df["year"].min()) >= 2016
    assert int(df["year"].max()) <= 2025
    assert (df["river_discharge_mean_m3s_v2"] >= 0).all()

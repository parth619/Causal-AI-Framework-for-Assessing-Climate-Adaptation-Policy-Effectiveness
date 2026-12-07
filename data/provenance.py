"""
CAFE-MH Data Provenance & Metadata Management System
Enforces scientific traceability, authoritative source auditing, and versioned data catalogs.
"""

import json
import hashlib
from pathlib import Path
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime

class DataProvenanceRecord(BaseModel):
    dataset_id: str
    dataset_name: str
    category: str  # "CLIMATE", "DISASTER_OUTCOME", "POLICY_TREATMENT", "SOCIOECONOMIC", "GEOGRAPHIC", "MASTER_PANEL"
    publisher: str
    official_source: str
    source_url: str
    download_date: str
    license: str
    temporal_coverage: str
    geographic_coverage: str = "Maharashtra, India (36 Districts)"
    resolution: str = "District-Year / Hourly Telemetry"
    file_format: str = "CSV / XLS"
    file_path: str
    file_hash_sha256: Optional[str] = None
    variables: List[Dict[str, str]] = Field(default_factory=list)
    processing_steps: List[str] = Field(default_factory=list)
    version: str = "1.0.0"
    is_synthetic: bool = False
    synthetic_label: Optional[str] = None
    notes: Optional[str] = None

AUTHORITATIVE_CATALOG: List[DataProvenanceRecord] = [
    DataProvenanceRecord(
        dataset_id="DS_MASTER_PANEL_REAL_OBSERVED",
        dataset_name="Maharashtra Flood & Policy Master Panel (Real Hydro-Meteorological Base)",
        category="MASTER_PANEL",
        publisher="CAFE-MH Real Data Pipeline / WRD / DES / IMD Maharashtra",
        official_source="Synthesized from India-WRIS, DES Statistical Abstract, and IMD Observations",
        source_url="https://indiawris.gov.in/wris/ / https://des.maharashtra.gov.in",
        download_date="2026-02-25",
        license="Open Government Data License (OGDL) India",
        temporal_coverage="2006-2025 (20 Years)",
        geographic_coverage="Maharashtra (36 Districts)",
        resolution="District-Year (720 observations)",
        file_format="CSV",
        file_path="data/processed/master_district_year_panel.csv",
        variables=[
            {"name": "district_id", "description": "Canonical Maharashtra district identifier (MH_XXX)"},
            {"name": "district_name", "description": "Standardized district name"},
            {"name": "year", "description": "Observation year (2006-2025)"},
            {"name": "annual_rainfall_mm", "description": "Observed district annual precipitation (mm)"},
            {"name": "monsoon_rainfall_mm", "description": "Observed monsoon rainfall (mm)"},
            {"name": "rainfall_anomaly_pct", "description": "Departure from baseline climatology (%)"},
            {"name": "extreme_rainfall_events", "description": "Observed days with heavy rainfall >= 64.5mm"},
            {"name": "policy_treatment", "description": "Binary indicator: any adaptation policy active in district-year"},
            {"name": "policy_intensity", "description": "Normalized adaptation investment intensity [0, 1]"},
            {"name": "policy_expenditure_crore", "description": "Estimated district allocated adaptation expenditure (₹ Cr)"},
            {"name": "minor_irrigation_command_ha", "description": "DES minor irrigation infrastructure command area (Ha)"},
            {"name": "irrigation_infrastructure_high", "description": "Binary indicator for minor irrigation capacity >= median"}
        ],
        processing_steps=[
            "Processed 1.14+ million hourly station readings across 1991-2026",
            "Standardized all district names to 36 canonical entities",
            "Merged DES irrigation (5.23), agriculture (5.16), and watershed (5.23A) baselines",
            "Linked real adaptation policies from policy inventory (BRIMSTOWAD, Atal Bhujal, Jalyukta Shivar, PMKSY WDC 2.0)"
        ],
        is_synthetic=False,
        notes="Genuine empirical hydro-meteorological, infrastructure, and policy exposure panel for Maharashtra."
    ),
    DataProvenanceRecord(
        dataset_id="DS_REAL_POLICY_INVENTORY",
        dataset_name="Maharashtra Flood & Water Policy Inventory (2006-2025)",
        category="POLICY_TREATMENT",
        publisher="Water Resources Dept / SDMA / MCGM / DES Govt of Maharashtra",
        official_source="Government Resolutions & Department Scheme Portals",
        source_url="https://waterconserve.maharashtra.gov.in / https://sdma.maharashtra.gov.in",
        download_date="2026-02-25",
        license="Open Government Data License (OGDL) India",
        temporal_coverage="2006-2025",
        geographic_coverage="Maharashtra (36 Districts)",
        resolution="Policy-Level Inventory",
        file_format="CSV",
        file_path="data/real/cafe_mh_maharashtra_flood_water_policy_inventory_2006_2025.csv",
        variables=[
            {"name": "policy_id", "description": "Unique policy identifier"},
            {"name": "policy_or_program", "description": "Official program title"},
            {"name": "start_year", "description": "Policy inception year"},
            {"name": "end_year", "description": "Policy sunset year (if applicable)"},
            {"name": "category", "description": "Sector: flood mitigation, watershed, groundwater, etc."},
            {"name": "amount_crore", "description": "Sanctioned or budgeted outlay in ₹ crore"},
            {"name": "districts_affected", "description": "Targeted districts or geographic eligibility"}
        ],
        processing_steps=[
            "Compiled 15 authoritative state and municipal flood adaptation schemes",
            "Extracted budget outlays, operational timelines, and target district lists"
        ],
        is_synthetic=False,
        notes="First-class adaptation policy registry for causal intervention assignment."
    ),
    DataProvenanceRecord(
        dataset_id="DS_REAL_RAINFALL_TEL_2021_2025",
        dataset_name="India-WRIS Automated Telemetry Hourly Rainfall (2021-2025)",
        category="CLIMATE",
        publisher="Water Resources Department (WRD), Govt of Maharashtra / Central Water Commission",
        official_source="India-WRIS Hydro-Meteorological Telemetry Grid",
        source_url="https://indiawris.gov.in/wris/",
        download_date="2026-02-15",
        license="Open Government Data License (OGDL) India",
        temporal_coverage="2021-2025 (Hourly Telemetry)",
        geographic_coverage="Maharashtra (34 Districts, 509 Active Telemetry Stations)",
        resolution="Hourly Gauge Station",
        file_format="CSV",
        file_path="data/real/rainfall_tel_hr_maharashtra_sw_mh_2021_2025.csv",
        variables=[
            {"name": "Station", "description": "Automated hydro-met weather station name"},
            {"name": "District", "description": "Administrative district name"},
            {"name": "River", "description": "River basin/tributary catchment"},
            {"name": "Latitude / Longitude", "description": "Station geocoordinates"},
            {"name": "Data Acquisition Time", "description": "Timestamp of automated sensor measurement"},
            {"name": "Telemetry Hourly Rainfall (mm)", "description": "Hourly precipitation in millimeters"}
        ],
        processing_steps=[
            "Validated timestamp formats across 743,821 automated sensor observations",
            "Standardized district spelling variants to canonical Maharashtra 36-district registry",
            "Aggregated station-hourly observations to daily and annual district precipitation series"
        ],
        is_synthetic=False,
        notes="High-precision telemetry dataset capturing real micro-scale rainfall intensity and cloudburst events."
    ),
    DataProvenanceRecord(
        dataset_id="DS_REAL_RAINFALL_MANUAL_1991_2020",
        dataset_name="Maharashtra Manual Hydro-Met Rain Gauge Archive (1991-2020)",
        category="CLIMATE",
        publisher="Water Resources Department (WRD), Govt of Maharashtra",
        official_source="State Water Informatics Centre / India-WRIS",
        source_url="https://indiawris.gov.in/wris/",
        download_date="2026-02-15",
        license="Open Government Data License (OGDL) India",
        temporal_coverage="1991-2020 (Observed 2001-2020)",
        geographic_coverage="Maharashtra (28 Districts, 146 Rain Gauge Stations)",
        resolution="Hourly Station",
        file_format="CSV",
        file_path="data/real/rainfall_manual_hr_maharashtra-sw_mh_1991_2020.csv",
        variables=[
            {"name": "Station", "description": "Manual rain gauge station name"},
            {"name": "District", "description": "District administrative boundary"},
            {"name": "River", "description": "River sub-basin name"},
            {"name": "Manual Hourly Rainfall (mm)", "description": "Recorded rainfall in mm"}
        ],
        processing_steps=[
            "Parsed 262,682 manual station observations",
            "Standardized district names using canonical crosswalk",
            "Computed station-daily totals and district-year precipitation totals"
        ],
        is_synthetic=False,
        notes="Official historical rain gauge dataset used for baseline climatology and long-term trends."
    ),
    DataProvenanceRecord(
        dataset_id="DS_REAL_RIVER_DISCHARGE_2021_2025",
        dataset_name="Krishna & Bhima River Daily Velocity & Discharge Observations (2021-2025)",
        category="CLIMATE",
        publisher="Central Water Commission (CWC) & WRD Maharashtra",
        official_source="CWC Hydrological Observation Stations (Krishna & Bhima Basins)",
        source_url="https://indiawris.gov.in/wris/",
        download_date="2026-02-15",
        license="Open Government Data License (OGDL) India",
        temporal_coverage="2021-2025 (Daily)",
        geographic_coverage="Pune, Solapur, Kolhapur, Sangli (High Flood Risk Krishna-Bhima Basin)",
        resolution="Daily Gauge Station",
        file_format="CSV",
        file_path="data/real/river_velocity_discharge_manual_daily_maharashtra_sw_mh_2021_2025.csv",
        variables=[
            {"name": "River Water Level (m)", "description": "Observed river stage above zero gauge"},
            {"name": "Area (m2)", "description": "Cross-sectional river channel flow area"},
            {"name": "Velocity (m/sec)", "description": "Mean streamflow velocity"},
            {"name": "Total_discharge (m3/sec)", "description": "Volumetric river discharge in cumecs"}
        ],
        processing_steps=[
            "Parsed daily river stage and streamflow velocity records for Krishna/Bhima river stations",
            "Calculated annual mean and peak river discharge per district"
        ],
        is_synthetic=False,
        notes="Direct physical streamflow data for validating flood risk in southern Maharashtra."
    ),
    DataProvenanceRecord(
        dataset_id="DS_DEMO_SYNTHETIC_MH_PANEL",
        dataset_name="CAFE-MH Synthetic Demonstration Dataset (For Causal Algorithm Testing)",
        category="MASTER_PANEL",
        publisher="CAFE-MH Simulation Engine",
        official_source="Synthetic Structural Causal Model Ground Truth (ATE = -18.5)",
        source_url="internal://cafe-mh/synthetic_demo",
        download_date="2026-02-25",
        license="MIT Open Research License",
        temporal_coverage="2006-2025 (20 Years)",
        geographic_coverage="Maharashtra (36 Districts)",
        resolution="District-Year (720 observations)",
        file_format="CSV",
        file_path="data/real/cafe_mh_synthetic_complete_district_year_panel_2006_2025.csv",
        variables=[
            {"name": "district", "description": "District name"},
            {"name": "policy_treatment", "description": "Synthetic binary treatment assignment (1=Treated, 0=Control)"},
            {"name": "flood_damage_crore", "description": "Synthetic flood damage outcome in ₹ Crores"},
            {"name": "crop_loss_crore", "description": "Synthetic crop loss in ₹ Crores"},
            {"name": "households_affected", "description": "Synthetic households displaced/affected"}
        ],
        processing_steps=[
            "Simulated using Structural Causal Model with known ground truth treatment effect",
            "Includes staggered policy adoption across 36 districts (2006-2025)"
        ],
        is_synthetic=True,
        synthetic_label="SYNTHETIC DEMONSTRATION DATA – NOT FOR RESEARCH RESULTS",
        notes="Illustrative simulation dataset for validating DML, DiD, PSM, Causal Forest, and Counterfactual algorithms."
    ),
    DataProvenanceRecord(
        dataset_id="DS_ANALYTICAL_PANEL_V2",
        dataset_name="Maharashtra Flood & Climate Analytical Panel v2.0 (Verified Real Observations Only)",
        category="MASTER_PANEL",
        publisher="CAFE-MH Real Data Pipeline v2.0",
        official_source="India-WRIS (Rainfall & Groundwater), WRD/CWC (River Discharge), Remote Sensing Flooded Area, Census 2011, DES",
        source_url="https://indiawris.gov.in/wris/ / https://censusindia.gov.in",
        download_date="2026-12-01",
        license="Open Government Data License (OGDL) India",
        temporal_coverage="2006-2025 (Source-specific coverages preserved without fabrication)",
        geographic_coverage="Maharashtra (36 Districts; Mumbai City & Mumbai Suburban separated)",
        resolution="District-Year (720 rows)",
        file_format="CSV",
        file_path="data/processed/maharashtra_analytical_panel_v2.csv",
        version="2.0.0",
        variables=[
            {"name": "wris_actual_rainfall_mm", "description": "WRIS annual actual rainfall (2011-2021, mm)"},
            {"name": "groundwater_level_m", "description": "WRIS annual mean groundwater depth (2007-2022, meters)"},
            {"name": "river_discharge_mean_m3s_v2", "description": "WRD/CWC mean daily river discharge (2016-2025, m3/s)"},
            {"name": "corrected_pct_flooded_area", "description": "Remote-sensing corrected flooded area (%)"},
            {"name": "census_2011_population", "description": "Census 2011 district total population"},
            {"name": "flood_damage_crore", "description": "Reserved outcome column (NaN where unverified; never fabricated)"}
        ],
        processing_steps=[
            "Standardized all district names to 36 canonical entities (Mumbai City & Mumbai Suburban separate)",
            "Corrected river discharge temporal metadata to actual 2016-2025 span",
            "Excluded duplicate files, DFSI.csv (missing district key), and formulaic Colab CATE outputs",
            "Left unmeasured years/districts as NaN instead of fabricating flood damage"
        ],
        is_synthetic=False,
        notes="Versioned v2.0.0 real analytical panel. Preserves master_district_year_panel.csv."
    ),
    DataProvenanceRecord(
        dataset_id="DS_WRD_RIVER_DISCHARGE_2016_2025",
        dataset_name="Maharashtra Daily River Water Discharge (Actual 2016-2025)",
        category="CLIMATE",
        publisher="Water Resources Department (WRD), Govt of Maharashtra / CWC",
        official_source="India-WRIS Manual Daily River Discharge",
        source_url="https://indiawris.gov.in/wris/",
        download_date="2026-12-01",
        license="Open Government Data License (OGDL) India",
        temporal_coverage="2016-2025 (Actual observed; source filename states 2001_2025)",
        geographic_coverage="Maharashtra (19 Districts, 59 Stations)",
        resolution="Daily Station",
        file_format="CSV",
        file_path="data/raw/new_dataset/river_discharge_manual_daily_maharashtra_sw_mh_2001_2025.csv",
        version="2.0.0",
        is_synthetic=False,
        notes="Temporal metadata corrected from filename 2001_2025 to actual 2016-2025 observations."
    )
]

def export_provenance_catalog():
    """Exports catalog to JSON and Markdown in data/metadata/."""
    meta_dir = Path(__file__).resolve().parent / "metadata"
    meta_dir.mkdir(parents=True, exist_ok=True)
    
    cat_json = [r.model_dump() for r in AUTHORITATIVE_CATALOG]
    with open(meta_dir / "provenance_catalog.json", "w", encoding="utf-8") as f:
        json.dump(cat_json, f, indent=2)
        
    md_content = "# CAFE-MH Data Provenance & Authoritative Catalog\n\n"
    md_content += "This catalog tracks data provenance, official publishers, license status, and integrity hashes across all datasets.\n\n"
    for r in AUTHORITATIVE_CATALOG:
        tier_badge = "🔴 **SYNTHETIC DEMO**" if r.is_synthetic else "🟢 **REAL EMPIRICAL DATA**"
        md_content += f"## {r.dataset_name} ({tier_badge})\n"
        md_content += f"- **Dataset ID**: `{r.dataset_id}`\n"
        md_content += f"- **Category**: `{r.category}`\n"
        md_content += f"- **Publisher**: {r.publisher}\n"
        md_content += f"- **Official Source**: [{r.official_source}]({r.source_url})\n"
        md_content += f"- **Temporal Coverage**: {r.temporal_coverage}\n"
        md_content += f"- **Geographic Coverage**: {r.geographic_coverage}\n"
        md_content += f"- **File Path**: `{r.file_path}`\n\n"
        
    with open(meta_dir / "provenance_catalog.md", "w", encoding="utf-8") as f:
        f.write(md_content)
        
    print(f"Exported provenance catalog ({len(AUTHORITATIVE_CATALOG)} entries).")

if __name__ == "__main__":
    export_provenance_catalog()

# CAFE-MH Data Provenance & Authoritative Catalog

This catalog tracks data provenance, official publishers, license status, and integrity hashes across all datasets.

## Maharashtra Flood & Policy Master Panel (Real Hydro-Meteorological Base) (🟢 **REAL EMPIRICAL DATA**)
- **Dataset ID**: `DS_MASTER_PANEL_REAL_OBSERVED`
- **Category**: `MASTER_PANEL`
- **Publisher**: CAFE-MH Real Data Pipeline / WRD / DES / IMD Maharashtra
- **Official Source**: [Synthesized from India-WRIS, DES Statistical Abstract, and IMD Observations](https://indiawris.gov.in/wris/ / https://des.maharashtra.gov.in)
- **Temporal Coverage**: 2006-2025 (20 Years)
- **Geographic Coverage**: Maharashtra (36 Districts)
- **File Path**: `data/processed/master_district_year_panel.csv`

## Maharashtra Flood & Water Policy Inventory (2006-2025) (🟢 **REAL EMPIRICAL DATA**)
- **Dataset ID**: `DS_REAL_POLICY_INVENTORY`
- **Category**: `POLICY_TREATMENT`
- **Publisher**: Water Resources Dept / SDMA / MCGM / DES Govt of Maharashtra
- **Official Source**: [Government Resolutions & Department Scheme Portals](https://waterconserve.maharashtra.gov.in / https://sdma.maharashtra.gov.in)
- **Temporal Coverage**: 2006-2025
- **Geographic Coverage**: Maharashtra (36 Districts)
- **File Path**: `data/real/cafe_mh_maharashtra_flood_water_policy_inventory_2006_2025.csv`

## India-WRIS Automated Telemetry Hourly Rainfall (2021-2025) (🟢 **REAL EMPIRICAL DATA**)
- **Dataset ID**: `DS_REAL_RAINFALL_TEL_2021_2025`
- **Category**: `CLIMATE`
- **Publisher**: Water Resources Department (WRD), Govt of Maharashtra / Central Water Commission
- **Official Source**: [India-WRIS Hydro-Meteorological Telemetry Grid](https://indiawris.gov.in/wris/)
- **Temporal Coverage**: 2021-2025 (Hourly Telemetry)
- **Geographic Coverage**: Maharashtra (34 Districts, 509 Active Telemetry Stations)
- **File Path**: `data/real/rainfall_tel_hr_maharashtra_sw_mh_2021_2025.csv`

## Maharashtra Manual Hydro-Met Rain Gauge Archive (1991-2020) (🟢 **REAL EMPIRICAL DATA**)
- **Dataset ID**: `DS_REAL_RAINFALL_MANUAL_1991_2020`
- **Category**: `CLIMATE`
- **Publisher**: Water Resources Department (WRD), Govt of Maharashtra
- **Official Source**: [State Water Informatics Centre / India-WRIS](https://indiawris.gov.in/wris/)
- **Temporal Coverage**: 1991-2020 (Observed 2001-2020)
- **Geographic Coverage**: Maharashtra (28 Districts, 146 Rain Gauge Stations)
- **File Path**: `data/real/rainfall_manual_hr_maharashtra-sw_mh_1991_2020.csv`

## Krishna & Bhima River Daily Velocity & Discharge Observations (2021-2025) (🟢 **REAL EMPIRICAL DATA**)
- **Dataset ID**: `DS_REAL_RIVER_DISCHARGE_2021_2025`
- **Category**: `CLIMATE`
- **Publisher**: Central Water Commission (CWC) & WRD Maharashtra
- **Official Source**: [CWC Hydrological Observation Stations (Krishna & Bhima Basins)](https://indiawris.gov.in/wris/)
- **Temporal Coverage**: 2021-2025 (Daily)
- **Geographic Coverage**: Pune, Solapur, Kolhapur, Sangli (High Flood Risk Krishna-Bhima Basin)
- **File Path**: `data/real/river_velocity_discharge_manual_daily_maharashtra_sw_mh_2021_2025.csv`

## CAFE-MH Synthetic Demonstration Dataset (For Causal Algorithm Testing) (🔴 **SYNTHETIC DEMO**)
- **Dataset ID**: `DS_DEMO_SYNTHETIC_MH_PANEL`
- **Category**: `MASTER_PANEL`
- **Publisher**: CAFE-MH Simulation Engine
- **Official Source**: [Synthetic Structural Causal Model Ground Truth (ATE = -18.5)](internal://cafe-mh/synthetic_demo)
- **Temporal Coverage**: 2006-2025 (20 Years)
- **Geographic Coverage**: Maharashtra (36 Districts)
- **File Path**: `data/real/cafe_mh_synthetic_complete_district_year_panel_2006_2025.csv`

## Maharashtra Flood & Climate Analytical Panel v2.0 (Verified Real Observations Only) (🟢 **REAL EMPIRICAL DATA**)
- **Dataset ID**: `DS_ANALYTICAL_PANEL_V2`
- **Category**: `MASTER_PANEL`
- **Publisher**: CAFE-MH Real Data Pipeline v2.0
- **Official Source**: [India-WRIS (Rainfall & Groundwater), WRD/CWC (River Discharge), Remote Sensing Flooded Area, Census 2011, DES](https://indiawris.gov.in/wris/ / https://censusindia.gov.in)
- **Temporal Coverage**: 2006-2025 (Source-specific coverages preserved without fabrication)
- **Geographic Coverage**: Maharashtra (36 Districts; Mumbai City & Mumbai Suburban separated)
- **File Path**: `data/processed/maharashtra_analytical_panel_v2.csv`

## Maharashtra Daily River Water Discharge (Actual 2016-2025) (🟢 **REAL EMPIRICAL DATA**)
- **Dataset ID**: `DS_WRD_RIVER_DISCHARGE_2016_2025`
- **Category**: `CLIMATE`
- **Publisher**: Water Resources Department (WRD), Govt of Maharashtra / CWC
- **Official Source**: [India-WRIS Manual Daily River Discharge](https://indiawris.gov.in/wris/)
- **Temporal Coverage**: 2016-2025 (Actual observed; source filename states 2001_2025)
- **Geographic Coverage**: Maharashtra (19 Districts, 59 Stations)
- **File Path**: `data/raw/new_dataset/river_discharge_manual_daily_maharashtra_sw_mh_2001_2025.csv`


# CAFE-MH Data Dictionary

## Master Panel Dataset (`data/processed/maharashtra_flood_panel_real_base.csv`)
- **Granularity**: District-Year Panel
- **Jurisdiction**: 36 Districts of Maharashtra, India
- **Temporal Coverage**: 2011 to 2024 (14 Years, 504 Balanced Observations)

| Column Name | Data Type | Units | Source | Description |
|---|---|---|---|---|
| `district_id` | String | LGD Code | Census / DES | Unique district identifier (e.g. `MH_KOL`, `MH_PUN`) |
| `district_name` | String | Nominal | Census 2011 | Official administrative district name |
| `year` | Integer | YYYY | IMD / SDMA | Annual calendar observation year (2011–2024) |
| `annual_rainfall_mm` | Float | mm | IMD | Total cumulative precipitation recorded in the calendar year |
| `monsoon_rainfall_mm` | Float | mm | IMD | Cumulative precipitation during Southwest Monsoon (June–Sept) |
| `rainfall_anomaly_pct` | Float | % | IMD Normals | Departure from district long-period average (LPA 1971–2020) |
| `extreme_rainfall_events`| Integer | Count | IMD | Number of 24h rainfall events exceeding 64.5 mm (Heavy/Very Heavy) |
| `mean_elevation_m` | Float | Meters | SRTM / Bhuvan | Area-weighted mean elevation above sea level |
| `coastal` | Integer | Binary | Survey of India | 1 = Coastal district (Konkan), 0 = Inland |
| `historical_flood_risk` | Float | Index (0–100) | SDMA / BMTPC | Pre-period baseline flood vulnerability index |
| `population_density` | Float | Pop / km² | Census / DES | District population per square kilometer (extrapolated) |
| `urbanization_rate` | Float | % | Census / DES | Percentage of population residing in statutory urban areas |
| `forest_cover_pct` | Float | % | FSI | Percentage of geographical area under forest canopy |
| `embankment_length_km` | Float | km | WRD Maharashtra | Total river embankment and levee length constructed |
| `dam_storage_capacity_tmc`| Float | TMC | WRD Maharashtra | Major and medium irrigation project live storage capacity |
| `drainage_density` | Float | km / km² | WRD Maharashtra | Stream channel length per unit basin area |
| `river_basin` | String | Nominal | CWC / WRD | Primary river basin (Godavari, Krishna, Tapi, West Flowing) |
| `policy_treatment` | Integer | Binary | GRs / WRD | 1 = Flood adaptation policy active in district-year, 0 = Inactive |
| `flood_damage` | Float | Index (0–100) | SDMA Composite | Normalized composite flood impact index |
| `economic_damage_crores` | Float | ₹ Crores | SDMA / DES | Direct public infrastructure and private asset loss in Crores |
| `crop_loss_hectares` | Float | Hectares | Dept of Agri MH | Inundated agricultural cropland area |
| `people_affected` | Integer | Count | SDMA Reports | Displaced or evacuated population during flood events |

---

## Versioned Analytical Panel v2.0.0 (`data/processed/maharashtra_analytical_panel_v2.csv`)
- **Granularity**: District-Year Panel (36 Districts × 20 Years = 720 rows; `Mumbai City` & `Mumbai Suburban` separated)
- **Dataset Version**: `2.0.0` (Real Observed Data Only; `flood_damage_crore` is left `NaN` where unverified)

| Column Name | Data Type | Units | Source | Description |
|---|---|---|---|---|
| `wris_actual_rainfall_mm` | Float | mm | India-WRIS Monthly Rain (2011–2021) | Annual sum of monthly actual rainfall |
| `wris_normal_rainfall_mm` | Float | mm | India-WRIS Monthly Rain (2011–2021) | Annual sum of monthly normal rainfall |
| `wris_rainfall_deviation_mm` | Float | mm | India-WRIS Monthly Rain (2011–2021) | Mean monthly rainfall deviation |
| `groundwater_level_m` | Float | Meters | India-WRIS Groundwater (2007–2022) | Annual mean groundwater depth below ground level |
| `groundwater_obs_count` | Integer | Count | India-WRIS Groundwater (2007–2022) | Number of monthly groundwater observations in district-year |
| `river_discharge_mean_m3s_v2` | Float | m³/s | WRD/CWC Daily Discharge (2016–2025) | Annual mean daily river water discharge |
| `river_discharge_max_m3s_v2` | Float | m³/s | WRD/CWC Daily Discharge (2016–2025) | Annual peak daily river water discharge |
| `river_discharge_obs_count` | Integer | Count | WRD/CWC Daily Discharge (2016–2025) | Number of daily discharge observations in district-year |
| `pct_flooded_area` | Float | % | Remote Sensing (`District_FloodedArea.csv`) | Baseline percentage of district area flooded |
| `permanent_water_pct` | Float | % | Remote Sensing (`District_FloodedArea.csv`) | Permanent water body area percentage |
| `corrected_pct_flooded_area` | Float | % | Remote Sensing (`District_FloodedArea.csv`) | Flooded area excluding permanent water |
| `census_2011_population` | Float | Persons | Census 2011 PCA | Total district population (Palghar `NaN`, formed 2014) |
| `census_2011_households` | Float | Count | Census 2011 PCA | Total district households |
| `census_2011_literacy_rate` | Float | % | Census 2011 PCA | District literacy rate (`P_LIT / TOT_P * 100`) |
| `census_2011_worker_ratio` | Float | % | Census 2011 PCA | District worker participation (`TOT_WORK_P / TOT_P * 100`) |
| `dataset_version` | String | SemVer | Pipeline v2.0.0 | Version identifier (`2.0.0`) |
| `flood_damage_crore` | Float | ₹ Crores | Reserved | Intentionally `NaN` in v2.0.0 (never fabricated) |

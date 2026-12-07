# CAFE-MH: Complete Technical Documentation — Modules, Algorithms, Model Implementations and Experimental Results

**Subtitle:** Causal AI Framework for Assessing Climate Adaptation Policy Effectiveness in Maharashtra  
**Prepared by:** Parth Parkhi (PBL Group 64)  
**Department:** Computer Science and Engineering, Symbiosis Institute of Technology, Nagpur  
**Academic Year:** 2026–27 | **Project Guide:** Prof. Ansar Sheikh  

---

## Table of Contents

1. Executive Project Overview & Technical Stack  
2. Complete System Architecture & Database Schema  
3. Actual Datasets & Data Ingestion Pipeline (`v2.0.0` vs `v1` vs Synthetic)  
4. Comprehensive Module-by-Module Documentation (All Discovered Modules)  
5. Causal Inference & Machine Learning Models (Theory, Code & Viva Guide)  
6. Verified Experimental Results & Diagnostics  
7. Model Comparison Matrix  
8. Testing, Validation & Quality Assurance  
9. Honest Limitations & Future Scope  

---

## 1. Executive Project Overview & Technical Stack

**CAFE-MH** is a full-stack quasi-experimental causal inference and geospatial climate intelligence platform built to evaluate whether climate adaptation and flood-mitigation policies in Maharashtra produce measurable, statistically robust impacts across the state's 36 districts (2006–2025). Unlike purely predictive dashboards that confuse correlation with policy impact, CAFE-MH separates **causal identification** (DAG backdoor adjustment, propensity overlap, Neyman-orthogonal Double Machine Learning, Two-Way Fixed Effects DiD, Matching, IPW, X-Learner CATE, and Refutation Stress Tests) from **predictive modeling** (Random Forest, LightGBM, Linear/Logistic Regression).

### Verified Technology Stack (from `pyproject.toml` & `frontend/package.json`)

| Layer | Technologies & Versions | Source |
| :--- | :--- | :--- |
| **Frontend** | React `18.3.1`, TypeScript `5.4.5`, Vite `5.2.13`, Tailwind CSS `3.4.4`, React Router `6.23.1`, Axios `1.7.2`, Leaflet `1.9.4` / `react-leaflet` `4.2.1`, Plotly `2.33.0` / `react-plotly.js` `2.6.0`, Lucide Icons `0.395.0` | `frontend/package.json` |
| **Backend API** | FastAPI `>=0.111.0`, Uvicorn `>=0.30.0`, Pydantic `>=2.7.0`, SQLAlchemy `>=2.0.30`, Alembic `>=1.13.0`, `python-jose[cryptography]`, `passlib[bcrypt]` | `pyproject.toml` |
| **Database** | PostgreSQL (`cafe_mh` via `psycopg2-binary>=2.9.9`) with SQLite fallback (`cafe_mh.db`) | `backend/app/models/database.py` |
| **Causal & ML Engine** | `scikit-learn>=1.4.0`, `statsmodels>=0.14.0`, `scipy>=1.12.0`, `networkx>=3.2.0`, `dowhy>=0.11.1`, `econml>=0.15.0`, `lightgbm` | `pyproject.toml`, `model_evaluation_service.py` |
| **Testing & Build** | `pytest>=8.1.0`, `pytest-asyncio>=0.23.0`, `httpx>=0.27.0`, `tsc && vite build` | `pyproject.toml`, `frontend/package.json` |

---

## 2. Complete System Architecture & Database Schema

CAFE-MH follows a layered client-server architecture:
1. **React + TypeScript SPA (`frontend/src/App.tsx`)**: 18 protected research modules wrapped in `ErrorBoundary`, `ThemeProvider`, `AuthProvider`, and `ResearchProvider`. All API requests flow through `frontend/src/api/client.ts` (`Axios` with JWT Bearer interceptor). All outcome units are centralized in `getOutcomeUnit()` (`frontend/src/utils/format.ts`) so non-monetary outcomes display `mm`, `m`, `m³/s`, `days`, or `%` and never `INR Crore` or `₹ Cr`.
2. **FastAPI REST Backend (`backend/app/main.py`, `backend/app/api/v1/router.py`)**: Mounts 8 API routers under `/api/v1` (`/auth`, `/districts`, `/datasets`, `/policies`, `/analysis`, `/counterfactual`, `/recommendations`, `/reports`) plus `/api/health` and `/api/v1/health`. On startup (`lifespan`), it creates tables, generates the master panel if missing, and seeds 36 districts, 11 dataset records, 34 policies, and the default researcher account.
3. **Service Layer (`backend/app/services/`)**: `AnalysisService`, `AuthService`, `ReportService`, and `ModelEvaluationService`.
4. **Causal Inference Engine (`causal_engine/`)**: `CAFEMHCausalEngine` orchestrates `CausalGraph`, `OverlapAnalyzer`, 6 estimators (`DMLEstimator`, `CausalForestEstimator`, `DiDEstimator`, `PropensityEstimator`, `OLSEstimator`), `CounterfactualEngine`, `RefutationBattery`, and `PolicyRecommendationEngine`.
5. **Relational Database (`backend/app/models/entities.py`)**: 11 normalized SQLAlchemy tables (`users`, `districts`, `datasets`, `policies`, `policy_implementations`, `analysis_runs`, `treatment_effects`, `heterogeneous_effects`, `counterfactual_records`, `robustness_records`, `policy_recommendations`, `audit_logs` — 12 ORM classes total; `analysis_runs` is the central hub).
6. **Deployment (`docker-compose.yml`, `docker/Dockerfile.backend`, `docker/Dockerfile.frontend`, `docker/nginx.conf`)**: Multi-container setup with PostgreSQL, FastAPI/Uvicorn, and Nginx serving the React production bundle.

---

## 3. Actual Datasets & Data Ingestion Pipeline (`v2.0.0` vs `v1` vs Synthetic)

### Pipeline Stages (`data/pipeline_real_ingest.py`)
1. **Strict District Standardization (`build_comprehensive_district_mapping`, `map_district_strict`)**: Normalizes all 36 canonical Maharashtra districts (handling historical renames: *Ahmednagar → Ahilyanagar*, *Aurangabad → Chhatrapati Sambhajinagar*, *Osmanabad → Dharashiv*, *Bombay → Mumbai City/Suburban*, *Raigarh → Raigad*, *Buldana → Buldhana*).
2. **Hydrological & Meteorological Ingestion (`step2`, `step3`, `step8`)**:
   - **WRIS Monthly Rainfall (2011–2021)** (`parthparkhi21_17960744085916896.csv`): Aggregated to `wris_actual_rainfall_mm` (374/720 rows, 34/36 districts).
   - **IMD/WRIS Station Telemetry (`step2`)**: Produces `extreme_rainfall_events` (days > 64.5 mm) and `max_24h_rainfall_mm` (238/720 rows, 34/36 districts).
   - **WRIS Monthly Groundwater (2007–2022)** (`parthparkhi21_17960744997298014.csv`): Filtered to `[0, 200]` m, aggregated to `groundwater_level_m` (510/720 rows, 34/36 districts, 2007–2021 valid means).
   - **WRD/CWC Daily River Discharge (Actual 2016–2025)** (`river_discharge_manual_daily_maharashtra_sw_mh_2001_2025.csv`): Deduplicated on `(Station, Data Acquisition Time)`, producing `river_discharge_mean_m3s_v2` and `river_discharge_max_m3s_v2` (92/720 rows, 19/36 districts, 2016–2025). Temporal metadata was explicitly corrected from the misleading `2001_2025` filename.
   - **District Flooded Area (`District_FloodedArea.csv`)**: Static remote-sensing baseline across all 36 districts (`pct_flooded_area`, `permanent_water_pct`, `corrected_pct_flooded_area`, 720/720 rows).
   - **Census 2011 (`2011-IndiaStateDistSbDistTwnWrd-0000.xlsx`)**: Extracted 35/36 districts (`700/720` rows; Palghar was formed in 2014 and is left `NaN`).
   - **Policy Inventory (`cafe_mh_maharashtra_flood_water_policy_inventory_2006_2025.csv`)**: 15 verified schemes mapped to `policy_treatment`, `policy_count`, and `policy_expenditure_crore` (`720/720` rows).
3. **Real vs. Derived vs. Synthetic Separation**:
   - **`maharashtra_analytical_panel_v2.csv` (`v2.0.0`, 720 × 34)**: Real observed data only. `flood_damage_crore` has **0/720** verified observations (`NaN`), so causal/predictive runs on `flood_damage_crore` in `v2.0.0` are blocked with `DATA NOT READY`.
   - **`master_district_year_panel.csv` (`v1`, 720 × 43)**: Legacy panel containing derived/formula-based `flood_damage_crore` (`results/real_model_evaluation.json` from `2026-09-20` was run on this file).
   - **`maharashtra_flood_synthetic_demo.csv` (`synthetic_demo_1.0`, 720 rows)**: Explicit synthetic demonstration mode (`is_synthetic = True`) used only when Demo Mode is toggled.

### Verified Variable Coverage Table (`data/processed/maharashtra_analytical_panel_v2.csv`, 720 rows × 34 columns)

| Variable | Source | Unit | Available Obs | District Coverage | Year Coverage | Data Type |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `district_id`, `district_name`, `division` | Canonical District Registry | — | 720 / 720 | 36 / 36 | 2006–2025 | Real (Admin) |
| `year` | Panel Grid | year | 720 / 720 | 36 / 36 | 2006–2025 | Real (Time) |
| `area_sq_km`, `mean_elevation_m`, `coastal`, `coastal_distance_km`, `center_lat`, `center_lon` | DSA / Geographic Baselines | km², m, bool, km, deg | 720 / 720 | 36 / 36 | 2006–2025 | Real (Static) |
| `historical_flood_risk` | Historical Vulnerability Class | category | 720 / 720 | 36 / 36 | 2006–2025 | Derived (Categorical) |
| `dataset_version`, `data_tier` | Pipeline v2.0.0 Metadata | string | 720 / 720 | 36 / 36 | 2006–2025 | Metadata |
| `flood_damage_crore` | Unverified in v2.0.0 | units | **0 / 720** | **0 / 36** | **N/A** | **Missing (Never Fabricated)** |
| `extreme_rainfall_events` | IMD / WRIS Telemetry | days | 238 / 720 | 34 / 36 | 2006–2025 | Real (Observed) |
| `max_24h_rainfall_mm` | IMD / WRIS Telemetry | mm | 238 / 720 | 34 / 36 | 2006–2025 | Real (Observed) |
| `wris_actual_rainfall_mm` | India-WRIS Monthly Rainfall | mm | 374 / 720 | 34 / 36 | 2011–2021 | Real (Observed) |
| `wris_normal_rainfall_mm` | India-WRIS Monthly Normal | mm | 374 / 720 | 34 / 36 | 2011–2021 | Real (Observed) |
| `wris_rainfall_deviation_mm` | India-WRIS Monthly Deviation | mm | 264 / 720 | 33 / 36 | 2014–2021 | Real (Observed) |
| `groundwater_level_m` | India-WRIS Monthly GW | m | 510 / 720 | 34 / 36 | 2007–2021 | Real (Observed) |
| `groundwater_obs_count` | India-WRIS GW Count | count | 544 / 720 | 34 / 36 | 2007–2022 | Real (Count) |
| `river_discharge_mean_m3s_v2` | WRD / CWC Daily Discharge | m³/s | 92 / 720 | 19 / 36 | 2016–2025 | Real (Observed) |
| `river_discharge_max_m3s_v2` | WRD / CWC Daily Discharge | m³/s | 92 / 720 | 19 / 36 | 2016–2025 | Real (Observed) |
| `river_discharge_obs_count` | WRD / CWC Observation Count | count | 92 / 720 | 19 / 36 | 2016–2025 | Real (Count) |
| `pct_flooded_area`, `permanent_water_pct`, `corrected_pct_flooded_area` | Remote Sensing (`District_FloodedArea.csv`) | % | 720 / 720 | 36 / 36 | Static | Real (Remote Sensing) |
| `census_2011_population`, `households`, `literacy_rate`, `worker_ratio` | Census of India 2011 | count / % | 700 / 720 | 35 / 36 | Static (2011) | Real (Palghar `NaN`) |
| `policy_treatment`, `policy_count`, `policy_expenditure_crore` | MH Policy Inventory (2006–2025) | binary / count / units | 720 / 720 | 36 / 36 | 2006–2025 | Derived (Policy Exposure) |

---

## 4. Comprehensive Module-by-Module Documentation

All **18 protected frontend pages** (plus `LoginPage`, `SignUpPage`, and internal `ModelEvaluationService`) were verified in `frontend/src/App.tsx` and `backend/app/api/v1/router.py`:

1. **Main Dashboard (`DashboardPage.tsx`, `/`)**: Executive KPI overview, quick causal run launcher, estimator comparison chart, and real-vs-demo mode toggle. Connects to `/api/v1/analysis/latest` and `/api/v1/analysis/run`.
2. **Data Sources & Ingestion (`DataPage.tsx`, `/data`, `pipeline_real_ingest.py`)**: Displays official data provenance, ingestion status, and raw-to-panel lineage (`GET /api/v1/datasets/inventory`, `GET /api/v1/datasets/district_mapping`).
3. **Dataset Management (`DatasetManagerPage.tsx`, `/datasets`, `datasets.py`)**: Lists all 11 seeded datasets with SHA-256 hashes, row counts, synthetic flags, CSV upload (`POST /api/v1/datasets/upload`), preprocessing trigger (`POST /api/v1/datasets/process`), variable metadata (`GET /api/v1/datasets/{{id}}/variables`), and row previews (`GET /api/v1/datasets/{{id}}/preview`).
4. **Data Quality Audit (`DataQualityPage.tsx`, `/data-quality`, `datasets.py`)**: Computes missingness rates, column types, and readiness checks (`GET /api/v1/datasets/{{id}}/quality`).
5. **Maharashtra District Map (`MaharashtraMapPage.tsx`, `MaharashtraMap.tsx`, `/map`, `districts.py`)**: Interactive Leaflet choropleth + CARTO Voyager basemap (`VITE_CARTO_API_KEY`) over all 36 Maharashtra districts (`GET /api/v1/districts/geojson`, `GET /api/v1/districts/map-layers`) supporting rainfall, groundwater, river discharge, flooded area, and policy coverage layers.
6. **District Explorer (`DistrictsPage.tsx`, `/districts`, `districts.py`)**: District-level profile table and 2006–2025 time-series inspector (`GET /api/v1/districts`, `GET /api/v1/districts/{{id}}/timeseries`).
7. **Policy Registry (`PolicyManagerPage.tsx`, `/policies`, `policies.py`)**: Tracks 34 Maharashtra policies (15 core inventory + 19 enriched records) with lifecycle status, budget separation (`approved`, `allocated`, `released`, `actual`), district coverage, and causal readiness checks (`GET /api/v1/policies`, `/timeline`, `/{{id}}/evidence`, `/{{id}}/budgets`, `/{{id}}/coverage`, `/{{id}}/causal-readiness`).
8. **Policy Recommendations (`PolicyRecommendationsPage.tsx`, `/recommendations`, `recommendations.py`, `policy_insights.py`)**: Translates ATE, 95% CI, overlap diagnostics, and refutation pass rates into structured recommendations (`SUPPORT`, `FURTHER_EVALUATION`, `TARGETED_MODIFICATION`, `CAUTION`) aligned with SDG 13.1 (`GET /api/v1/recommendations/{{analysis_id}}`).
9. **Analysis Configuration (`AnalysisConfigPage.tsx`, `/analysis`, `causal.py`)**: Configures treatment variable (7 policy options), verified outcome variable, adjustment set, estimator, and refutation toggle, with pre-flight readiness validation (`GET /api/v1/analysis/readiness`, `POST /api/v1/analysis/run`).
10. **Analysis Results & Treatment Effects (`AnalysisResultsPage.tsx`, `TreatmentEffectsPage.tsx`, `/results`, `/effects`, `causal.py`, `analysis_service.py`)**: Displays multi-estimator ATE/ATT results, SEs, 95% CIs, p-values, and overlap diagnostics (`GET /api/v1/analysis/{{run_id}}`).
11. **Heterogeneous Treatment Effects & Causal Forest (`HeterogeneousEffectsPage.tsx`, `/heterogeneity`, `causal_forest.py`)**: Visualizes district-level CATE forest plots (`CATEForestPlot.tsx`) via `GET /api/v1/analysis/{{run_id}}/district-effects`.
12. **DAG Builder (`DAGBuilderPage.tsx`, `/dag`, `dag.py`)**: Renders the NetworkX Structural Causal Model (`DAGViewer.tsx`) identifying confounders, mediators, effect modifiers, and colliders (`GET /api/v1/analysis/dag`).
13. **Counterfactual Analysis (`CounterfactualSimulatorPage.tsx`, `/counterfactual`, `counterfactual.py`)**: Simulates district-year what-if scenarios $Y(1)$ vs $Y(0)$ with ±15% bounded support extrapolation warnings (`POST /api/v1/counterfactual/run`).
14. **Robustness & Refutation Tests (`RobustnessRefutationPage.tsx`, `/robustness`, `battery.py`)**: Displays the 4-pillar refutation battery (Placebo Treatment, Random Common Cause, 80% Data Subset, VanderWeele E-Value).
15. **Outcome Drivers (`WhyFactorsPage.tsx`, `/why`, `causal.py`, `model_evaluation_service.py`)**: Computes dynamic Random Forest predictive feature importances (`GET /api/v1/analysis/factors`). *Explicitly labeled as predictive association, NOT causal policy effect.*
16. **Reports & Report Generation (`ReportsPage.tsx`, `/report`, `reports.py`, `report_service.py`)**: Generates 12-section structured policy evaluation reports (`POST /api/v1/reports/generate`).
17. **Authentication & Settings (`LoginPage.tsx`, `SignUpPage.tsx`, `SettingsPage.tsx`, `auth.py`, `auth_service.py`)**: JWT HS256 authentication, bcrypt password hashing, role-based researcher accounts (`48` users in DB), and theme/demo settings.
18. **Internal Model Evaluation Pipeline (`model_evaluation_service.py`, `evaluate_real_models.py`)**: Preserved internally for offline model benchmarking and `artifacts/` generation; `ModelEvaluationPage` was intentionally removed from public website routing in Phase 8.

---

## 5. Causal Inference & Machine Learning Models (Theory, Code & Viva Guide)

> **Critical Distinction (Viva Essential):** **Predictive ML** (LightGBM, Random Forest, Linear/Logistic Regression) learns $P(Y \mid X)$ to minimize forecasting error ($R^2$, RMSE, AUC). Feature importance shows *which variables help predict $Y$*, NOT what happens if we intervene. **Causal Inference** (DML, DiD, PSM, IPW, Panel FE OLS, X-Learner Causal Forest) estimates the interventional effect $\mathbb{E}[Y(1) - Y(0)]$ after controlling for confounding $W$ identified by the Causal DAG.

### Causal Inference Models (`causal_engine/estimators/`)
1. **Double Machine Learning (`DMLEstimator`, `dml.py`)**: Implements Robinson-style Partially Linear Regression ($Y = \theta T + g(X) + \varepsilon$, $T = m(X) + \eta$) using 5-fold cross-fitting, `RandomForestRegressor(n_estimators=100, max_depth=6, min_samples_leaf=3)` for $g(X)$, `RandomForestClassifier(n_estimators=100, max_depth=5, min_samples_leaf=3)` for $m(X)$, Neyman-orthogonal score $\hat{\theta} = \sum \tilde{T}_i \tilde{Y}_i / \sum \tilde{T}_i^2$, and district-clustered standard errors.
2. **Difference-in-Differences TWFE (`DiDEstimator`, `did.py`)**: Fits $Y_{it} = \beta T_{it} + \alpha_i + \lambda_t + \gamma' X_{it} + \varepsilon_{it}$ with district & year fixed effects, district-clustered SEs, and a dynamic event-study joint Wald $F$-test on pre-treatment leads ($k < -1$) for parallel trends.
3. **Propensity Score Matching (`PropensityEstimator.fit_psm`, `propensity.py`)**: Estimates ATT via 1:1 nearest-neighbor Euclidean matching on logistic propensity scores $\hat{e}(X)$ with caliper $0.2 \cdot \text{SD}(\hat{e})$.
4. **Inverse Probability Weighting (`PropensityEstimator.fit_ipw`, `propensity.py`)**: Estimates ATE via Hajek stabilized weights $w_i = P(T=1)/\hat{e}(X_i)$ (treated) and $(1-P(T=1))/(1-\hat{e}(X_i))$ (control), 1%–99% quantile trimming, 200 bootstrap resamples for SE, and Effective Sample Size (ESS).
5. **Panel Fixed Effects OLS (`OLSEstimator`, `ols.py`)**: Parametric linear benchmark with district and year dummies and district-clustered SEs.
6. **Causal Forest / X-Learner CATE (`CausalForestEstimator`, `causal_forest.py`)**: Implements a 2-stage **X-Learner** using `RandomForestRegressor(n_estimators=150, max_depth=6, min_samples_leaf=4)` for response surfaces $\hat{\mu}_0(X), \hat{\mu}_1(X)$ and CATE forests $\hat{\tau}_0(X), \hat{\tau}_1(X)$, combined as $\hat{\tau}(x) = \hat{e}(x)\hat{\tau}_0(x) + (1-\hat{e}(x))\hat{\tau}_1(x)$ and aggregated by district.

### Predictive Machine Learning Models (`backend/app/services/model_evaluation_service.py`)
1. **LightGBM (`LGBMRegressor`, `LGBMClassifier`)**: Gradient boosted decision trees (`n_estimators=120, max_depth=4, learning_rate=0.05, num_leaves=15, min_child_samples=10`) inside a `Pipeline` with median imputation, evaluated via temporal holdout (`year >= test_start_year`) and 5-fold `GroupKFold(district_id)`.
2. **Random Forest (`RandomForestRegressor`, `RandomForestClassifier`)**: Bagged ensemble (`n_estimators=150, max_depth=6, min_samples_leaf=3` in v2 evaluation; `n_estimators=100` in legacy v1 evaluation).
3. **Linear & Logistic Regression**: Standardized linear baselines (`StandardScaler` + `LinearRegression` / `LogisticRegression`).

---

## 6. Verified Experimental Results & Diagnostics

### 6.1 V2.0.0 Causal Results: `policy_treatment → groundwater_level_m`
*Source:* `artifacts/causal_results/causal_policy_treatment_groundwater_level_m_20261201_181057_e0885a.json` (`dataset_version = "2.0.0"`, `is_synthetic = false`, `n = 510` [`237` treated, `273` control], adjustment set: `area_sq_km`, `mean_elevation_m`, `coastal`, `coastal_distance_km`, `corrected_pct_flooded_area`, `census_2011_population`).

| Estimator | Estimate (m) | Std. Error | 95% CI | p-value | Sample (`n`) | Significance ($p<0.05$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **DML (Random Forest)** | `+0.1098` | `0.1574` | `[-0.1988, 0.4183]` | `0.48561` | `510` | Not Significant |
| **DiD (Two-Way FE)** | `+0.0303` | `0.1904` | `[-0.3429, 0.4035]` | `0.87369` | `510` | Not Significant |
| **Panel FE OLS** | `+0.0303` | `0.1904` | `[-0.3429, 0.4035]` | `0.87369` | `510` | Not Significant |
| **PSM (1:1 Caliper, ATT)** | `+0.0654` | `0.1013` | `[-0.1332, 0.2639]` | `0.51879` | `474` | Not Significant |
| **Causal Forest (X-Learner)** | `+0.0752` | `0.0301` | `[0.0162, 0.1343]` | `0.01256` | `510` | Significant (narrow tree-var SE) |
| **IPW (Stabilized)** | `+0.7634` | `0.1999` | `[0.3715, 1.1552]` | `0.00013` | `510` | Significant (Divergent) |

**Why IPW (`+0.7634 m`) Differs from DML/DiD/PSM/OLS (`+0.03` to `+0.11 m`):**
1. **No Outcome Model & No District/Year Fixed Effects:** IPW computes a purely propensity-weighted difference in raw outcome means ($\hat{\mu}_1 - \hat{\mu}_0$). Unlike DiD/Panel FE OLS (which absorb time-invariant district hydrogeology $\alpha_i$ and year shocks $\lambda_t$) and DML (which residualizes $Y$ via Random Forest $\hat{g}(X)$), IPW leaves secular time trends and regional aquifer differences in $Y$.
2. **Correlation Between Policy Rollout & Time:** `policy_treatment = 1` occurs predominantly in later years (2015–2021), so raw weighted means conflate multi-year rainfall/extraction trends with treatment.
3. **Propensity & Balance Sensitivity:** Propensity scores span `[0.1414, 0.7489]` in the artifact run (and `[0.067, 0.8163]` with the DAG backdoor set, where `max_smd_after = 0.1798`, `trimmed_count = 7`, `ESS = 417.11 / 510`). Inverse weights amplify outcome differences in less-balanced strata.

### 6.2 V2.0.0 Overlap & Refutation Diagnostics
- **Overlap (`causal_diagnostics/...e0885a.json`):** `has_sufficient_overlap = true`, `violations_count = 0`, `max_smd_before = 0.5486`, `max_smd_after = 0.0422` (`EXCELLENT`).
- **Refutations:** Placebo Treatment **PASS** (`0.1098 → -0.0071`), Data Subset 80% **PASS** (`0.1098 → 0.1071`), Random Common Cause **WARNING** (`0.1098 → 0.2128`, `93.72%` shift), VanderWeele E-Value **FAIL** (`E = 1.28`, sensitive to plausible unmeasured confounding).

### 6.3 V2.0.0 Predictive ML Results (`artifacts/metrics/*.json`)

| Target Variable (Task) | Sample (`Train / Test`) | Best Model | Temporal Test Metrics | 5-Fold GroupKFold | Source Artifact |
| :--- | :---: | :--- | :--- | :---: | :--- |
| `groundwater_level_m` (Reg.) | `510` (`408 / 102`) | `lightgbm_regressor` | $R^2=0.3984$, RMSE=`1.6134 m`, MAE=`1.3372 m` | $R^2=0.2211 \pm 0.2465$ | `groundwater_level_m_regression_...d1e385.json` |
| `wris_actual_rainfall_mm` (Reg.) | `374` (`272 / 102`) | `random_forest_regressor` / `lightgbm` | LightGBM $R^2=-0.0972$, RMSE=`2468.12 mm`; RF $R^2=-0.0962$ | LightGBM $R^2=0.6066 \pm 0.0875$ | `wris_actual_rainfall_mm_regression_...1f0dce.json` |
| `extreme_rainfall_events` (Reg.) | `238` (`108 / 130`) | `random_forest_regressor` | $R^2=-0.0915$, MAE=`8.8196 days`, RMSE=`14.5115 days` | $R^2=-0.0952 \pm 0.4801$ | `extreme_rainfall_events_regression_...9ad236.json` |
| `extreme_rainfall_events` (Cls.) | `238` (`108 / 130`) | `random_forest_classifier` | Acc=`0.6154`, F1=`0.4898`, ROC-AUC=`0.6386`, PR-AUC=`0.7386` | ROC-AUC=`0.7797 \pm 0.1339$ | `extreme_rainfall_events_classification_...6a430e.json` |

*Note on Legacy & Synthetic Results:* `results/real_model_evaluation.json` (`2026-09-20`) was evaluated on `master_district_year_panel.csv` (`v1`, derived `flood_damage_crore`, RF Test $R^2=0.8381$, DML ATE=`-47.2214`, $p=0.02116$). `artifacts/causal_results/...7bbb35.json` is an explicit **synthetic demo** (`dataset_version="synthetic_demo_1.0"`, DML ATE=`-58.4933`, $p=0.0$). Neither represents verified `v2.0.0` empirical flood-damage observations.

---

## 7. Model Comparison Matrix

| Model | Category | Purpose | Input | Output | Main Assumption | Evaluation |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **DML** | Causal | Estimate policy ATE | $T, Y, X$ | ATE, SE, 95% CI, $p$ | Unconfoundedness, Neyman orthogonality | CI, SE, $p$-value, Refutations |
| **DiD (TWFE)** | Causal | Compare treated vs control over time | $T_{it}, Y_{it}, \alpha_i, \lambda_t, X_{it}$ | Policy effect $\hat{\beta}$ | Parallel trends | Wald pre-trend $F$-test, CI, $p$ |
| **PSM** | Causal | Match comparable observations | $T, Y, X$ | ATT (`matched_pairs`) | Conditional exchangeability & overlap | SMD balance, CI, $p$ |
| **IPW** | Causal | Weight observations by propensity | $T, Y, \hat{e}(X)$ | ATE | Positivity & correct propensity model | ESS, SMD balance, Bootstrap CI |
| **Panel FE OLS** | Causal | Parametric linear benchmark | $T, Y, X, \alpha_i, \lambda_t$ | ATE | Linearity & strict exogeneity | $R^2$, Clustered SE, $p$ |
| **Causal Forest (X-Learner)** | Causal | Estimate heterogeneous effects | $T, Y, X$, district | District CATE & ATE | Unconfoundedness & overlap | Tree variance SE, CATE CI |
| **Random Forest** | Predictive | Predict outcomes / classify extremes | Features $X$ | $\hat{Y}$ or $\hat{P}(Y=1\|X)$ | i.i.d. / temporal stability | $R^2$, MAE, RMSE, F1, AUC |
| **LightGBM** | Predictive | Gradient-boosted prediction | Features $X$ | $\hat{Y}$ or $\hat{P}(Y=1\|X)$ | Generalization across districts/years | $R^2$, MAE, RMSE, GroupKFold |

---

## 8. Testing, Validation & Quality Assurance

- **Automated Backend & Causal Suite (`pytest -q`):** **58 passed**, 1 deprecation warning (`starlette.testclient`). Covers `tests/backend/` (`test_api.py`, `test_auth.py`, `test_map_layers_phase7.py`, `test_model_evaluation_v2.py`, `test_phase8_units_and_routing.py`, `test_policies_phase6.py`), `tests/causal_engine/` (`test_counterfactual.py`, `test_dag.py`, `test_estimators.py`, `test_overlap.py`, `test_phase5_enhancements.py`, `test_refutations.py`), and `tests/data/test_real_data_pipeline.py`.
- **Frontend Verification (`npx tsc --noEmit && npm run build`):** TypeScript check and Vite production bundle passed with 0 errors.
- **Database State:** PostgreSQL `cafe_mh` verified with `36` districts, `11` datasets, `34` policies, `48` users, and persisted `analysis_runs`.

---

## 9. Honest Limitations & Future Scope

1. **Zero Verified Monetary Flood-Damage Observations (`0/720`)** in `v2.0.0` prevents causal estimation of economic flood losses until official district-year disaster loss ledgers are digitized.
2. **Hydrological Missingness**: River discharge covers `19/36` districts (`92/720` rows, 2016–2025); WRIS rainfall ends in `2021` (`374/720`); groundwater ends in `2021` (`510/720`).
3. **Aggregate Binary Treatment & Unobserved Confounding**: `policy_treatment` aggregates heterogeneous schemes; E-Value `1.28` indicates sensitivity to unmeasured confounders (e.g., local aquifer geology, reservoir releases).
4. **Predictive Temporal Generalization Gap**: Negative temporal holdout $R^2$ on rainfall (`-0.0972`) and extreme rainfall (`-0.0915`) reflects high inter-annual monsoon volatility despite strong spatial GroupKFold $R^2$ (`0.6066`).
5. **Future Scope**: Integrate official SDMA/NDRF district-year flood loss ledgers, taluka/village-level work-order timestamps for staggered DiD (Callaway & Sant'Anna), and `econml.dml.CausalForestDML` with honest splitting.

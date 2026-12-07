"""
Generates the complete editable Markdown documentation and compiles
CAFE_MH_COMPLETE_TECHNICAL_DOCUMENTATION.pdf via A4 HTML + Headless Chrome.
"""

from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent.parent.parent
DOCS_DIR = Path(__file__).resolve().parent
MD_PATH = DOCS_DIR / "CAFE_MH_COMPLETE_TECHNICAL_DOCUMENTATION.md"
HTML_PATH = DOCS_DIR / "CAFE_MH_COMPLETE_TECHNICAL_DOCUMENTATION.html"
PDF_PATH = ROOT / "CAFE_MH_COMPLETE_TECHNICAL_DOCUMENTATION.pdf"

CHROME_EXE = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")

# Inline Vector SVGs for Architecture, ER Diagram, and Causal/ML Workflows
SVG_SYSTEM_ARCH = """
<svg viewBox="0 0 820 390" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:780px;height:auto;font-family:'Segoe UI',Arial,sans-serif;">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"/>
    </marker>
  </defs>
  <rect x="10" y="10" width="800" height="370" rx="10" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.2"/>
  <text x="410" y="34" text-anchor="middle" font-size="13" font-weight="700" fill="#0f172a">CAFE-MH End-to-End System Architecture (Verified Source Code)</text>

  <!-- Layer 1: Frontend -->
  <rect x="40" y="52" width="740" height="58" rx="7" fill="#ecfdf5" stroke="#059669" stroke-width="1.4"/>
  <text x="60" y="73" font-size="11.5" font-weight="700" fill="#065f46">1. Presentation Layer: React 18 + TypeScript + Vite + Tailwind + Leaflet + Plotly</text>
  <text x="60" y="92" font-size="10" fill="#1e293b">18 Protected Research Modules (App.tsx) | AuthContext, ResearchContext, ThemeContext | format.ts (getOutcomeUnit) | Axios client.ts</text>

  <line x1="410" y1="110" x2="410" y2="128" stroke="#334155" stroke-width="1.5" marker-end="url(#arrow)"/>

  <!-- Layer 2: FastAPI -->
  <rect x="40" y="130" width="740" height="54" rx="7" fill="#eff6ff" stroke="#2563eb" stroke-width="1.4"/>
  <text x="60" y="151" font-size="11.5" font-weight="700" fill="#1e40af">2. API &amp; Validation Layer: FastAPI (backend/app/main.py) + Pydantic v2 Schemas</text>
  <text x="60" y="169" font-size="10" fill="#1e293b">Routers (/api/v1): auth | districts | datasets | policies | causal | counterfactual | recommendations | reports + JWT &amp; CORS</text>

  <line x1="410" y1="184" x2="410" y2="202" stroke="#334155" stroke-width="1.5" marker-end="url(#arrow)"/>

  <!-- Layer 3: Services -->
  <rect x="40" y="204" width="740" height="54" rx="7" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.4"/>
  <text x="60" y="225" font-size="11.5" font-weight="700" fill="#115e59">3. Service &amp; Orchestration Layer (backend/app/services/)</text>
  <text x="60" y="243" font-size="10" fill="#1e293b">AnalysisService | AuthService | ReportService | ModelEvaluationService (internal evaluation &amp; /factors)</text>

  <line x1="220" y1="258" x2="220" y2="278" stroke="#334155" stroke-width="1.5" marker-end="url(#arrow)"/>
  <line x1="600" y1="258" x2="600" y2="278" stroke="#334155" stroke-width="1.5" marker-end="url(#arrow)"/>

  <!-- Layer 4: Causal Engine & Data -->
  <rect x="40" y="280" width="355" height="82" rx="7" fill="#fffbeb" stroke="#d97706" stroke-width="1.4"/>
  <text x="55" y="300" font-size="11" font-weight="700" fill="#92400e">4A. Causal &amp; ML Engine (causal_engine/)</text>
  <text x="55" y="317" font-size="9.5" fill="#1e293b">• DAG (NetworkX) &amp; OverlapAnalyzer (SMD)</text>
  <text x="55" y="332" font-size="9.5" fill="#1e293b">• DML, DiD (TWFE), PSM, IPW, OLS, X-Learner CF</text>
  <text x="55" y="347" font-size="9.5" fill="#1e293b">• CounterfactualEngine &amp; 4-Pillar RefutationBattery</text>

  <rect x="425" y="280" width="355" height="82" rx="7" fill="#f1f5f9" stroke="#475569" stroke-width="1.4"/>
  <text x="440" y="300" font-size="11" font-weight="700" fill="#0f172a">4B. Data, Storage &amp; Artifacts</text>
  <text x="440" y="317" font-size="9.5" fill="#1e293b">• PostgreSQL (cafe_mh) / SQLAlchemy ORM (11 tables)</text>
  <text x="440" y="332" font-size="9.5" fill="#1e293b">• data/processed/maharashtra_analytical_panel_v2.csv</text>
  <text x="440" y="347" font-size="9.5" fill="#1e293b">• artifacts/ (models .joblib, metrics, diagnostics JSON)</text>
</svg>
"""

SVG_ER_DIAGRAM = """
<svg viewBox="0 0 820 340" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:780px;height:auto;font-family:'Segoe UI',Arial,sans-serif;">
  <rect x="10" y="10" width="800" height="320" rx="10" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.2"/>
  <text x="410" y="32" text-anchor="middle" font-size="12.5" font-weight="700" fill="#0f172a">PostgreSQL Relational Schema (11 SQLAlchemy Entities — backend/app/models/entities.py)</text>

  <!-- Core Parent Tables -->
  <rect x="30" y="50" width="165" height="72" rx="6" fill="#ffffff" stroke="#0f766e" stroke-width="1.3"/>
  <text x="112" y="68" text-anchor="middle" font-size="10.5" font-weight="700" fill="#065f46">users</text>
  <text x="38" y="84" font-size="9" fill="#334155">PK id | email (unique)</text>
  <text x="38" y="97" font-size="9" fill="#334155">role | hashed_password</text>
  <text x="38" y="110" font-size="9" fill="#334155">is_active | created_at</text>

  <rect x="225" y="50" width="175" height="72" rx="6" fill="#ffffff" stroke="#0f766e" stroke-width="1.3"/>
  <text x="312" y="68" text-anchor="middle" font-size="10.5" font-weight="700" fill="#065f46">datasets</text>
  <text x="233" y="84" font-size="9" fill="#334155">PK id | dataset_id</text>
  <text x="233" y="97" font-size="9" fill="#334155">category | file_path | sha256</text>
  <text x="233" y="110" font-size="9" fill="#334155">row_count | is_synthetic</text>

  <rect x="430" y="50" width="175" height="72" rx="6" fill="#ffffff" stroke="#0f766e" stroke-width="1.3"/>
  <text x="517" y="68" text-anchor="middle" font-size="10.5" font-weight="700" fill="#065f46">policies</text>
  <text x="438" y="84" font-size="9" fill="#334155">PK id | policy_code | name</text>
  <text x="438" y="97" font-size="9" fill="#334155">lifecycle_status | verification</text>
  <text x="438" y="110" font-size="9" fill="#334155">budget fields | district_cov</text>

  <rect x="630" y="50" width="165" height="72" rx="6" fill="#ffffff" stroke="#0f766e" stroke-width="1.3"/>
  <text x="712" y="68" text-anchor="middle" font-size="10.5" font-weight="700" fill="#065f46">districts (36)</text>
  <text x="638" y="84" font-size="9" fill="#334155">PK id | district_id (unique)</text>
  <text x="638" y="97" font-size="9" fill="#334155">division | elevation | coastal</text>
  <text x="638" y="110" font-size="9" fill="#334155">lat/lon | baseline_rain</text>

  <!-- Central Hub: analysis_runs -->
  <rect x="220" y="150" width="370" height="76" rx="7" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.6"/>
  <text x="405" y="168" text-anchor="middle" font-size="11" font-weight="700" fill="#1e3a8a">analysis_runs (Central Causal Hub)</text>
  <text x="232" y="185" font-size="9" fill="#1e293b">PK id | run_id | FK user_id | FK dataset_id | FK policy_id</text>
  <text x="232" y="199" font-size="9" fill="#1e293b">treatment_variable | outcome_variable | estimator_chosen | status</text>
  <text x="232" y="213" font-size="9" fill="#1e293b">estimate_value | se | ci_lower | ci_upper | p_value | overlap_diagnostics</text>

  <!-- Auxiliary tables -->
  <rect x="30" y="158" width="165" height="58" rx="6" fill="#ffffff" stroke="#64748b" stroke-width="1.2"/>
  <text x="112" y="176" text-anchor="middle" font-size="10" font-weight="700" fill="#334155">audit_logs</text>
  <text x="38" y="192" font-size="9" fill="#475569">FK user_id | action</text>
  <text x="38" y="205" font-size="9" fill="#475569">resource_type | details_json</text>

  <rect x="615" y="158" width="180" height="58" rx="6" fill="#ffffff" stroke="#64748b" stroke-width="1.2"/>
  <text x="705" y="176" text-anchor="middle" font-size="10" font-weight="700" fill="#334155">policy_implementations</text>
  <text x="623" y="192" font-size="9" fill="#475569">FK policy_id | FK district_id</text>
  <text x="623" y="205" font-size="9" fill="#475569">implementation_year | status</text>

  <!-- Child tables of analysis_runs -->
  <rect x="25" y="255" width="145" height="58" rx="6" fill="#ffffff" stroke="#0284c7" stroke-width="1.2"/>
  <text x="97" y="273" text-anchor="middle" font-size="9.5" font-weight="700" fill="#0369a1">treatment_effects</text>
  <text x="33" y="288" font-size="8.5" fill="#334155">FK analysis_run_id</text>
  <text x="33" y="301" font-size="8.5" fill="#334155">estimator | est | SE | CI | p</text>

  <rect x="182" y="255" width="150" height="58" rx="6" fill="#ffffff" stroke="#0284c7" stroke-width="1.2"/>
  <text x="257" y="273" text-anchor="middle" font-size="9.5" font-weight="700" fill="#0369a1">heterogeneous_effects</text>
  <text x="190" y="288" font-size="8.5" fill="#334155">FK analysis_run_id | district</text>
  <text x="190" y="301" font-size="8.5" fill="#334155">cate_estimate | CI | drivers</text>

  <rect x="344" y="255" width="145" height="58" rx="6" fill="#ffffff" stroke="#0284c7" stroke-width="1.2"/>
  <text x="416" y="273" text-anchor="middle" font-size="9.5" font-weight="700" fill="#0369a1">counterfactual_records</text>
  <text x="352" y="288" font-size="8.5" fill="#334155">FK analysis_run_id | year</text>
  <text x="352" y="301" font-size="8.5" fill="#334155">Y_obs vs Y_cf | in_support</text>

  <rect x="501" y="255" width="145" height="58" rx="6" fill="#ffffff" stroke="#0284c7" stroke-width="1.2"/>
  <text x="573" y="273" text-anchor="middle" font-size="9.5" font-weight="700" fill="#0369a1">robustness_records</text>
  <text x="509" y="288" font-size="8.5" fill="#334155">FK analysis_run_id | test</text>
  <text x="509" y="301" font-size="8.5" fill="#334155">status | e_value | refuted</text>

  <rect x="658" y="255" width="142" height="58" rx="6" fill="#ffffff" stroke="#0284c7" stroke-width="1.2"/>
  <text x="729" y="273" text-anchor="middle" font-size="9.5" font-weight="700" fill="#0369a1">policy_recommendations</text>
  <text x="666" y="288" font-size="8.5" fill="#334155">FK analysis_run_id</text>
  <text x="666" y="301" font-size="8.5" fill="#334155">action_type | priority | SDG</text>

  <!-- Connector lines -->
  <line x1="112" y1="122" x2="112" y2="158" stroke="#64748b" stroke-width="1"/>
  <line x1="312" y1="122" x2="312" y2="150" stroke="#1d4ed8" stroke-width="1.1"/>
  <line x1="517" y1="122" x2="517" y2="150" stroke="#1d4ed8" stroke-width="1.1"/>
  <line x1="712" y1="122" x2="712" y2="158" stroke="#64748b" stroke-width="1"/>
  <line x1="405" y1="226" x2="97" y2="255" stroke="#0284c7" stroke-width="1"/>
  <line x1="405" y1="226" x2="257" y2="255" stroke="#0284c7" stroke-width="1"/>
  <line x1="405" y1="226" x2="416" y2="255" stroke="#0284c7" stroke-width="1"/>
  <line x1="405" y1="226" x2="573" y2="255" stroke="#0284c7" stroke-width="1"/>
  <line x1="405" y1="226" x2="729" y2="255" stroke="#0284c7" stroke-width="1"/>
</svg>
"""

SVG_WORKFLOW = """
<svg viewBox="0 0 820 175" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:780px;height:auto;font-family:'Segoe UI',Arial,sans-serif;">
  <defs>
    <marker id="arr2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0f766e"/>
    </marker>
  </defs>
  <rect x="10" y="10" width="800" height="155" rx="10" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.2"/>
  <text x="410" y="32" text-anchor="middle" font-size="12" font-weight="700" fill="#0f172a">Causal Inference Execution Workflow (CAFEMHCausalEngine.run_full_analysis)</text>

  <rect x="25" y="52" width="118" height="86" rx="6" fill="#ecfdf5" stroke="#059669" stroke-width="1.2"/>
  <text x="84" y="72" text-anchor="middle" font-size="10" font-weight="700" fill="#065f46">1. Readiness</text>
  <text x="84" y="88" text-anchor="middle" font-size="8.5" fill="#1e293b">validate_readiness()</text>
  <text x="84" y="102" text-anchor="middle" font-size="8.5" fill="#1e293b">Drop NaN T or Y</text>
  <text x="84" y="116" text-anchor="middle" font-size="8.5" fill="#1e293b">(never fabricate)</text>

  <line x1="143" y1="95" x2="158" y2="95" stroke="#0f766e" stroke-width="1.5" marker-end="url(#arr2)"/>

  <rect x="160" y="52" width="118" height="86" rx="6" fill="#ecfdf5" stroke="#059669" stroke-width="1.2"/>
  <text x="219" y="72" text-anchor="middle" font-size="10" font-weight="700" fill="#065f46">2. DAG &amp; Overlap</text>
  <text x="219" y="88" text-anchor="middle" font-size="8.5" fill="#1e293b">Backdoor set W</text>
  <text x="219" y="102" text-anchor="middle" font-size="8.5" fill="#1e293b">Propensity e(X)</text>
  <text x="219" y="116" text-anchor="middle" font-size="8.5" fill="#1e293b">SMD Balance Check</text>

  <line x1="278" y1="95" x2="293" y2="95" stroke="#0f766e" stroke-width="1.5" marker-end="url(#arr2)"/>

  <rect x="295" y="52" width="128" height="86" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="1.2"/>
  <text x="359" y="72" text-anchor="middle" font-size="10" font-weight="700" fill="#1e40af">3. 6 Estimators</text>
  <text x="359" y="88" text-anchor="middle" font-size="8.5" fill="#1e293b">DML | Causal Forest</text>
  <text x="359" y="102" text-anchor="middle" font-size="8.5" fill="#1e293b">DiD (TWFE) | IPW</text>
  <text x="359" y="116" text-anchor="middle" font-size="8.5" fill="#1e293b">PSM | Panel FE OLS</text>

  <line x1="423" y1="95" x2="438" y2="95" stroke="#0f766e" stroke-width="1.5" marker-end="url(#arr2)"/>

  <rect x="440" y="52" width="118" height="86" rx="6" fill="#fffbeb" stroke="#d97706" stroke-width="1.2"/>
  <text x="499" y="72" text-anchor="middle" font-size="10" font-weight="700" fill="#92400e">4. Refutations</text>
  <text x="499" y="88" text-anchor="middle" font-size="8.5" fill="#1e293b">Placebo | Random W</text>
  <text x="499" y="102" text-anchor="middle" font-size="8.5" fill="#1e293b">80% Subset</text>
  <text x="499" y="116" text-anchor="middle" font-size="8.5" fill="#1e293b">VanderWeele E-Value</text>

  <line x1="558" y1="95" x2="573" y2="95" stroke="#0f766e" stroke-width="1.5" marker-end="url(#arr2)"/>

  <rect x="575" y="52" width="220" height="86" rx="6" fill="#f1f5f9" stroke="#475569" stroke-width="1.2"/>
  <text x="685" y="72" text-anchor="middle" font-size="10" font-weight="700" fill="#0f172a">5. Persist &amp; Insights</text>
  <text x="685" y="88" text-anchor="middle" font-size="8.5" fill="#1e293b">Save AnalysisRun + child tables</text>
  <text x="685" y="102" text-anchor="middle" font-size="8.5" fill="#1e293b">PolicyRecommendationEngine</text>
  <text x="685" y="116" text-anchor="middle" font-size="8.5" fill="#1e293b">Return unit-aware JSON to UI</text>
</svg>
"""


def build_markdown() -> str:
    return r"""# CAFE-MH: Complete Technical Documentation — Modules, Algorithms, Model Implementations and Experimental Results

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
"""


def build_html(md_text: str) -> str:
    # Build rich A4 print-ready HTML directly with embedded SVG diagrams, MathML/clean equations, and 300-DPI PNG figures
    fig1 = (DOCS_DIR / "figures/fig1_panel_v2_coverage.png").as_uri()
    fig2 = (DOCS_DIR / "figures/fig2_causal_groundwater_estimators.png").as_uri()
    fig3 = (DOCS_DIR / "figures/fig3_propensity_overlap_smd.png").as_uri()
    fig4 = (DOCS_DIR / "figures/fig4_predictive_models_comparison.png").as_uri()

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>CAFE-MH: Complete Technical Documentation</title>
<style>
  @page {{
    size: A4;
    margin: 20mm 16mm 20mm 16mm;
    @top-left {{
      content: "CAFE-MH: Complete Technical Documentation";
      font-family: 'Segoe UI', Arial, sans-serif;
      font-size: 8pt;
      color: #64748b;
    }}
    @top-right {{
      content: "SIT Nagpur | CSE PBL Group 64";
      font-family: 'Segoe UI', Arial, sans-serif;
      font-size: 8pt;
      color: #64748b;
    }}
    @bottom-left {{
      content: "Academic Year 2026–27";
      font-family: 'Segoe UI', Arial, sans-serif;
      font-size: 8pt;
      color: #64748b;
    }}
    @bottom-right {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: 'Segoe UI', Arial, sans-serif;
      font-size: 8pt;
      font-weight: 600;
      color: #334155;
    }}
  }}
  @page :first {{
    @top-left {{ content: none; }}
    @top-right {{ content: none; }}
    @bottom-left {{ content: none; }}
    @bottom-right {{ content: none; }}
  }}
  body {{
    font-family: 'Segoe UI', Calibri, Arial, sans-serif;
    font-size: 10pt;
    line-height: 1.48;
    color: #1e293b;
    margin: 0;
    padding: 0;
  }}
  .cover {{
    page-break-after: always;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 245mm;
    padding: 12mm 6mm;
    border-top: 6px solid #065f46;
    border-bottom: 4px solid #0f766e;
  }}
  .cover-badge {{
    display: inline-block;
    background: #ecfdf5;
    color: #065f46;
    border: 1px solid #a7f3d0;
    padding: 4px 12px;
    border-radius: 4px;
    font-size: 9pt;
    font-weight: 700;
    letter-spacing: 0.6px;
    text-transform: uppercase;
  }}
  .cover h1 {{
    font-size: 22pt;
    line-height: 1.22;
    color: #0f172a;
    margin: 18px 0 10px 0;
    font-weight: 800;
  }}
  .cover-sub {{
    font-size: 12.5pt;
    color: #0f766e;
    font-weight: 600;
    margin-bottom: 24px;
  }}
  .cover-meta {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-left: 5px solid #065f46;
    border-radius: 6px;
    padding: 16px 20px;
    font-size: 10.5pt;
  }}
  .cover-meta table {{
    width: 100%;
    border-collapse: collapse;
    margin: 0;
  }}
  .cover-meta td {{
    border: none;
    padding: 5px 8px;
  }}
  .cover-meta td:first-child {{
    font-weight: 700;
    color: #334155;
    width: 34%;
  }}
  h1, h2, h3, h4 {{
    color: #0f172a;
    page-break-after: avoid;
    break-after: avoid;
  }}
  h2 {{
    font-size: 14.5pt;
    border-bottom: 2px solid #065f46;
    padding-bottom: 4px;
    margin-top: 22px;
    color: #065f46;
    page-break-before: always;
  }}
  h2.no-break {{
    page-break-before: auto;
  }}
  h3 {{
    font-size: 11.5pt;
    color: #0f766e;
    margin-top: 14px;
    margin-bottom: 6px;
  }}
  h4 {{
    font-size: 10.2pt;
    color: #1e293b;
    margin-top: 10px;
    margin-bottom: 4px;
  }}
  p {{ margin: 6px 0; }}
  ul, ol {{ margin: 5px 0 8px 0; padding-left: 20px; }}
  li {{ margin-bottom: 3px; }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0 14px 0;
    font-size: 8.6pt;
    page-break-inside: avoid;
    break-inside: avoid;
  }}
  table.long-table {{
    page-break-inside: auto;
    break-inside: auto;
  }}
  table.long-table tr {{
    page-break-inside: avoid;
    break-inside: avoid;
  }}
  th {{
    background: #065f46;
    color: #ffffff;
    font-weight: 700;
    text-align: left;
    padding: 6px 7px;
    border: 1px solid #065f46;
  }}
  td {{
    padding: 5px 7px;
    border: 1px solid #cbd5e1;
    vertical-align: top;
  }}
  tr:nth-child(even) td {{
    background: #f8fafc;
  }}
  code {{
    font-family: Consolas, 'Courier New', monospace;
    font-size: 8.6pt;
    background: #f1f5f9;
    color: #0f172a;
    padding: 1px 4px;
    border-radius: 3px;
  }}
  pre {{
    background: #0f172a;
    color: #e2e8f0;
    padding: 10px 12px;
    border-radius: 6px;
    font-family: Consolas, 'Courier New', monospace;
    font-size: 8.2pt;
    line-height: 1.4;
    overflow-x: auto;
    page-break-inside: avoid;
    break-inside: avoid;
  }}
  .eq-box {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-left: 4px solid #0284c7;
    padding: 8px 12px;
    margin: 8px 0;
    font-family: 'Cambria Math', 'Times New Roman', serif;
    font-size: 10.5pt;
    page-break-inside: avoid;
    break-inside: avoid;
  }}
  .callout {{
    background: #ecfdf5;
    border: 1px solid #a7f3d0;
    border-left: 4px solid #059669;
    padding: 9px 12px;
    border-radius: 4px;
    margin: 10px 0;
    font-size: 9.3pt;
    page-break-inside: avoid;
    break-inside: avoid;
  }}
  .callout-warn {{
    background: #fffbeb;
    border: 1px solid #fde68a;
    border-left: 4px solid #d97706;
    padding: 9px 12px;
    border-radius: 4px;
    margin: 10px 0;
    font-size: 9.3pt;
    page-break-inside: avoid;
    break-inside: avoid;
  }}
  .fig-block {{
    text-align: center;
    margin: 12px 0 14px 0;
    page-break-inside: avoid;
    break-inside: avoid;
  }}
  .fig-block img {{
    max-width: 100%;
    height: auto;
    border: 1px solid #e2e8f0;
    border-radius: 4px;
  }}
  .fig-cap {{
    font-size: 8.5pt;
    color: #475569;
    font-style: italic;
    margin-top: 4px;
  }}
  .toc-box {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 14px 18px;
  }}
  .toc-box ol {{
    margin: 6px 0;
    font-size: 10pt;
  }}
  .toc-box li {{
    margin-bottom: 5px;
    font-weight: 600;
  }}
</style>
</head>
<body>

<!-- COVER PAGE -->
<div class="cover">
  <div>
    <div class="cover-badge">Symbiosis Institute of Technology, Nagpur &bull; B.Tech CSE Project Documentation</div>
    <h1>CAFE-MH: Complete Technical Documentation</h1>
    <div class="cover-sub">Modules, Algorithms, Model Implementations and Experimental Results<br>
    <span style="font-size:10.5pt;color:#475569;font-weight:500;">Causal AI Framework for Assessing Climate Adaptation Policy Effectiveness in Maharashtra</span></div>
  </div>

  <div class="cover-meta">
    <table>
      <tr><td>Prepared by</td><td>Parth Parkhi</td></tr>
      <tr><td>PBL Group</td><td>Group 64</td></tr>
      <tr><td>Department</td><td>Computer Science and Engineering</td></tr>
      <tr><td>Institute</td><td>Symbiosis Institute of Technology, Nagpur</td></tr>
      <tr><td>Academic Year</td><td>2026–27</td></tr>
      <tr><td>Project Guide</td><td>Prof. Ansar Sheikh</td></tr>
      <tr><td>Verification Basis</td><td>Actual Repository Source Code, PostgreSQL State, Panel v2.0.0 &amp; Saved Artifacts</td></tr>
    </table>
  </div>

  <div style="font-size:8.8pt;color:#64748b;border-top:1px solid #cbd5e1;padding-top:10px;">
    <strong>Evidence &amp; Integrity Notice:</strong> Every module, API endpoint, equation, hyperparameter, and experimental metric in this document is traced directly to verified files in the CAFE-MH repository. Unverified or missing outcomes (such as <code>flood_damage_crore</code> in Panel <code>v2.0.0</code>, 0/720 observations) are explicitly disclosed and never fabricated.
  </div>
</div>

<!-- TABLE OF CONTENTS -->
<h2 class="no-break">Table of Contents</h2>
<div class="toc-box">
  <ol>
    <li>Executive Project Overview &amp; Verified Technical Stack</li>
    <li>Complete System Architecture, Database Schema &amp; Workflows</li>
    <li>Actual Datasets &amp; Data Ingestion Pipeline (v2.0.0 vs v1 vs Synthetic)</li>
    <li>Comprehensive Module-by-Module Technical Documentation</li>
    <li>Causal Inference &amp; Machine Learning Models (Equations, Code &amp; Viva Guide)</li>
    <li>Verified Experimental Results, IPW Divergence Analysis &amp; Diagnostics</li>
    <li>Model Comparison Matrix</li>
    <li>Testing, Validation &amp; Quality Assurance</li>
    <li>Honest Limitations &amp; Future Scope</li>
  </ol>
</div>

<!-- CHAPTER 1 -->
<h2>1. Executive Project Overview &amp; Verified Technical Stack</h2>
<p><strong>CAFE-MH</strong> (<em>Causal AI Framework for Assessing Climate Adaptation Policy Effectiveness in Maharashtra</em>) is a full-stack quasi-experimental causal inference and geospatial intelligence platform designed to evaluate whether state and municipal climate adaptation policies in Maharashtra produce measurable, statistically robust impacts across all <strong>36 districts</strong> over <strong>2006–2025</strong> (720 district-year observations).</p>

<div class="callout">
  <strong>Core Scientific Principle:</strong> CAFE-MH strictly separates <em>predictive machine learning</em> (learning <code>P(Y | X)</code> for forecasting and feature importance) from <em>causal inference</em> (estimating interventional policy effects <code>E[Y(1) - Y(0)]</code> via DAG backdoor adjustment, propensity overlap, Double Machine Learning, Two-Way Fixed Effects DiD, Matching, IPW, X-Learner Causal Forest, and Refutation Stress Tests).
</div>

<table>
  <thead>
    <tr><th>Layer</th><th>Verified Technologies &amp; Versions</th><th>Source Configuration</th></tr>
  </thead>
  <tbody>
    <tr><td><strong>Frontend</strong></td><td>React <code>18.3.1</code>, TypeScript <code>5.4.5</code>, Vite <code>5.2.13</code>, Tailwind CSS <code>3.4.4</code>, React Router <code>6.23.1</code>, Axios <code>1.7.2</code>, Leaflet <code>1.9.4</code> / <code>react-leaflet</code> <code>4.2.1</code>, Plotly <code>2.33.0</code>, Lucide <code>0.395.0</code></td><td><code>frontend/package.json</code></td></tr>
    <tr><td><strong>Backend API</strong></td><td>FastAPI <code>&gt;=0.111.0</code>, Uvicorn <code>&gt;=0.30.0</code>, Pydantic <code>&gt;=2.7.0</code>, SQLAlchemy <code>&gt;=2.0.30</code>, Alembic <code>&gt;=1.13.0</code>, <code>python-jose[cryptography]</code>, <code>passlib[bcrypt]</code></td><td><code>pyproject.toml</code></td></tr>
    <tr><td><strong>Database</strong></td><td>PostgreSQL (<code>cafe_mh</code> via <code>psycopg2-binary&gt;=2.9.9</code>) with SQLite fallback (<code>cafe_mh.db</code>)</td><td><code>backend/app/models/database.py</code></td></tr>
    <tr><td><strong>Causal &amp; ML</strong></td><td><code>scikit-learn&gt;=1.4.0</code>, <code>statsmodels&gt;=0.14.0</code>, <code>scipy&gt;=1.12.0</code>, <code>networkx&gt;=3.2.0</code>, <code>dowhy&gt;=0.11.1</code>, <code>econml&gt;=0.15.0</code>, <code>lightgbm</code></td><td><code>pyproject.toml</code>, <code>model_evaluation_service.py</code></td></tr>
    <tr><td><strong>Testing &amp; Build</strong></td><td><code>pytest&gt;=8.1.0</code>, <code>pytest-asyncio&gt;=0.23.0</code>, <code>httpx&gt;=0.27.0</code>, <code>tsc &amp;&amp; vite build</code></td><td><code>pyproject.toml</code>, <code>frontend/package.json</code></td></tr>
  </tbody>
</table>

<!-- CHAPTER 2 -->
<h2>2. Complete System Architecture, Database Schema &amp; Workflows</h2>
<p>The platform is organized into four decoupled layers: (1) a React + TypeScript Single Page Application, (2) a FastAPI REST API with Pydantic v2 validation and JWT authentication, (3) a Python service &amp; causal/ML engine layer, and (4) PostgreSQL relational storage paired with versioned CSV datasets and JSON/Joblib model artifacts.</p>

<div class="fig-block">
  {SVG_SYSTEM_ARCH}
  <div class="fig-cap">Figure 2.1: Verified end-to-end system architecture traced from <code>frontend/src/App.tsx</code> to <code>backend/app/main.py</code>, <code>causal_engine/</code>, and PostgreSQL.</div>
</div>

<h3>2.1 Relational Database Architecture (11 Tables)</h3>
<p>Defined in <code>backend/app/models/entities.py</code> with Alembic migrations in <code>alembic/versions/0001_extend_policies_registry.py</code> and <code>0002_widen_policy_columns.py</code>. <code>analysis_runs</code> acts as the central hub linking users, datasets, policies, and five child result tables via cascading foreign keys.</p>

<div class="fig-block">
  {SVG_ER_DIAGRAM}
  <div class="fig-cap">Figure 2.2: Entity-Relationship Diagram of the PostgreSQL schema (<code>cafe_mh</code>).</div>
</div>

<h3>2.2 Causal Inference Execution Workflow</h3>
<div class="fig-block">
  {SVG_WORKFLOW}
  <div class="fig-cap">Figure 2.3: End-to-end execution flow inside <code>CAFEMHCausalEngine.run_full_analysis()</code> (<code>causal_engine/engine.py</code>).</div>
</div>

<h3>2.3 Deployment Architecture</h3>
<p>Containerized deployment is configured in <code>docker-compose.yml</code>, <code>docker/Dockerfile.backend</code>, <code>docker/Dockerfile.frontend</code>, and <code>docker/nginx.conf</code>, orchestrating PostgreSQL, FastAPI/Uvicorn on port 8000, and Nginx serving the compiled Vite static bundle with reverse-proxied <code>/api/</code> requests.</p>

<!-- CHAPTER 3 -->
<h2>3. Actual Datasets &amp; Data Ingestion Pipeline</h2>
<p>Data ingestion and harmonization are implemented in <code>data/pipeline_real_ingest.py</code>. District names across heterogeneous government portals are mapped strictly onto the 36 canonical Maharashtra districts via <code>build_comprehensive_district_mapping()</code> and <code>map_district_strict()</code> (handling historical renames such as <em>Ahmednagar &rarr; Ahilyanagar</em>, <em>Aurangabad &rarr; Chhatrapati Sambhajinagar</em>, and <em>Osmanabad &rarr; Dharashiv</em>).</p>

<h3>3.1 Separation of Real, Derived, and Synthetic Datasets</h3>
<ul>
  <li><strong><code>data/processed/maharashtra_analytical_panel_v2.csv</code> (<code>v2.0.0</code>, 720 rows &times; 34 columns):</strong> Real observed data only. Built by <code>step8_integrate_new_datasets_v2()</code>. Crucially, <code>flood_damage_crore</code> contains <strong>0 / 720</strong> verified observations (<code>NaN</code>) and is never fabricated.</li>
  <li><strong><code>data/processed/master_district_year_panel.csv</code> (<code>v1</code>, 720 rows &times; 43 columns):</strong> Legacy analytical panel containing derived/formula-based <code>flood_damage_crore</code>; used by earlier <code>evaluate_real_models.py</code> runs (<code>results/real_model_evaluation.json</code>).</li>
  <li><strong><code>data/processed/maharashtra_flood_synthetic_demo.csv</code> (<code>synthetic_demo_1.0</code>, 720 rows):</strong> Explicitly flagged synthetic demonstration dataset (<code>is_synthetic = True</code>) used only when Demo Mode is enabled.</li>
</ul>

<div class="fig-block">
  <img src="{fig1}" alt="Panel v2.0.0 Variable Coverage"/>
  <div class="fig-cap">Figure 3.1: Verified non-null observation coverage across all 720 district-year rows in <code>maharashtra_analytical_panel_v2.csv</code> (<code>v2.0.0</code>).</div>
</div>

<h3>3.2 Complete Variable Coverage Table (Panel <code>v2.0.0</code> — 720 Rows &times; 34 Columns)</h3>
<table class="long-table">
  <thead>
    <tr><th>Variable</th><th>Source</th><th>Unit</th><th>Available Obs</th><th>Districts</th><th>Years</th><th>Data Type</th></tr>
  </thead>
  <tbody>
    <tr><td><code>district_id</code>, <code>district_name</code>, <code>division</code></td><td>Canonical District Registry</td><td>—</td><td>720 / 720</td><td>36 / 36</td><td>2006–2025</td><td>Real (Admin)</td></tr>
    <tr><td><code>year</code></td><td>Canonical Panel Grid</td><td>year</td><td>720 / 720</td><td>36 / 36</td><td>2006–2025</td><td>Real (Time)</td></tr>
    <tr><td><code>area_sq_km</code>, <code>mean_elevation_m</code>, <code>coastal</code>, <code>coastal_distance_km</code>, <code>center_lat</code>, <code>center_lon</code></td><td>DSA / Geographic Baselines</td><td>km&sup2;, m, bool, km, deg</td><td>720 / 720</td><td>36 / 36</td><td>2006–2025</td><td>Real (Static)</td></tr>
    <tr><td><code>historical_flood_risk</code></td><td>Historical Vulnerability Class</td><td>category</td><td>720 / 720</td><td>36 / 36</td><td>2006–2025</td><td>Derived (Categorical)</td></tr>
    <tr><td><code>dataset_version</code>, <code>data_tier</code></td><td>Pipeline v2.0.0 Metadata</td><td>string</td><td>720 / 720</td><td>36 / 36</td><td>2006–2025</td><td>Metadata</td></tr>
    <tr><td><code>flood_damage_crore</code></td><td>Unverified in v2.0.0</td><td>units</td><td><strong>0 / 720</strong></td><td><strong>0 / 36</strong></td><td><strong>N/A</strong></td><td><strong>Missing (Not Fabricated)</strong></td></tr>
    <tr><td><code>extreme_rainfall_events</code></td><td>IMD / WRIS Station Telemetry</td><td>days</td><td>238 / 720</td><td>34 / 36</td><td>2006–2025</td><td>Real (Observed)</td></tr>
    <tr><td><code>max_24h_rainfall_mm</code></td><td>IMD / WRIS Station Telemetry</td><td>mm</td><td>238 / 720</td><td>34 / 36</td><td>2006–2025</td><td>Real (Observed)</td></tr>
    <tr><td><code>wris_actual_rainfall_mm</code></td><td>India-WRIS Monthly Rainfall</td><td>mm</td><td>374 / 720</td><td>34 / 36</td><td>2011–2021</td><td>Real (Observed)</td></tr>
    <tr><td><code>wris_normal_rainfall_mm</code></td><td>India-WRIS Monthly Normal</td><td>mm</td><td>374 / 720</td><td>34 / 36</td><td>2011–2021</td><td>Real (Observed)</td></tr>
    <tr><td><code>wris_rainfall_deviation_mm</code></td><td>India-WRIS Monthly Deviation</td><td>mm</td><td>264 / 720</td><td>33 / 36</td><td>2014–2021</td><td>Real (Observed)</td></tr>
    <tr><td><code>groundwater_level_m</code></td><td>India-WRIS Monthly Groundwater</td><td>m</td><td>510 / 720</td><td>34 / 36</td><td>2007–2021</td><td>Real (Observed)</td></tr>
    <tr><td><code>groundwater_obs_count</code></td><td>India-WRIS GW Obs Count</td><td>count</td><td>544 / 720</td><td>34 / 36</td><td>2007–2022</td><td>Real (Count)</td></tr>
    <tr><td><code>river_discharge_mean_m3s_v2</code></td><td>WRD / CWC Daily Discharge</td><td>m&sup3;/s</td><td>92 / 720</td><td>19 / 36</td><td>2016–2025</td><td>Real (Observed)</td></tr>
    <tr><td><code>river_discharge_max_m3s_v2</code></td><td>WRD / CWC Daily Discharge</td><td>m&sup3;/s</td><td>92 / 720</td><td>19 / 36</td><td>2016–2025</td><td>Real (Observed)</td></tr>
    <tr><td><code>river_discharge_obs_count</code></td><td>WRD / CWC Obs Count</td><td>count</td><td>92 / 720</td><td>19 / 36</td><td>2016–2025</td><td>Real (Count)</td></tr>
    <tr><td><code>pct_flooded_area</code>, <code>permanent_water_pct</code>, <code>corrected_pct_flooded_area</code></td><td>Remote Sensing (<code>District_FloodedArea.csv</code>)</td><td>%</td><td>720 / 720</td><td>36 / 36</td><td>Static</td><td>Real (Remote Sensing)</td></tr>
    <tr><td><code>census_2011_population</code>, <code>households</code>, <code>literacy_rate</code>, <code>worker_ratio</code></td><td>Census of India 2011</td><td>count / %</td><td>700 / 720</td><td>35 / 36</td><td>Static (2011)</td><td>Real (Palghar <code>NaN</code>)</td></tr>
    <tr><td><code>policy_treatment</code>, <code>policy_count</code>, <code>policy_expenditure_crore</code></td><td>MH Policy Inventory (2006–2025)</td><td>binary / count / units</td><td>720 / 720</td><td>36 / 36</td><td>2006–2025</td><td>Derived (Policy Exposure)</td></tr>
  </tbody>
</table>

<!-- CHAPTER 4 -->
<h2>4. Comprehensive Module-by-Module Technical Documentation</h2>
<p>Every module discovered in <code>frontend/src/App.tsx</code> (18 protected modules + 2 auth pages) and <code>backend/app/api/v1/</code> is documented below against actual source files.</p>

<table class="long-table">
  <thead>
    <tr><th>Module &amp; Route</th><th>Frontend &amp; Backend Files</th><th>APIs &amp; DB Tables</th><th>Core Purpose, Algorithms &amp; Status</th></tr>
  </thead>
  <tbody>
    <tr><td><strong>1. Main Dashboard</strong><br><code>/</code></td><td><code>DashboardPage.tsx</code><br><code>causal.py</code>, <code>analysis_service.py</code></td><td><code>GET /analysis/latest</code>, <code>POST /analysis/run</code><br><code>analysis_runs</code>, <code>treatment_effects</code></td><td>Executive KPI summary, quick policy/outcome launcher, estimator bar chart, real-vs-demo toggle. Uses centralized <code>getOutcomeUnit()</code>. <em>Implemented &amp; Operational.</em></td></tr>
    <tr><td><strong>2. Data Sources &amp; Ingestion</strong><br><code>/data</code></td><td><code>DataPage.tsx</code><br><code>datasets.py</code>, <code>pipeline_real_ingest.py</code></td><td><code>GET /datasets/inventory</code>, <code>GET /datasets/district_mapping</code><br><code>datasets</code></td><td>Displays real data provenance, strict 36-district mapping, and raw-to-panel lineage. <em>Implemented &amp; Operational.</em></td></tr>
    <tr><td><strong>3. Dataset Management</strong><br><code>/datasets</code></td><td><code>DatasetManagerPage.tsx</code><br><code>datasets.py</code></td><td><code>GET /datasets</code>, <code>POST /datasets/upload</code>, <code>POST /datasets/process</code>, <code>/{{id}}/variables</code>, <code>/{{id}}/preview</code><br><code>datasets</code></td><td>Manages all 11 seeded datasets (SHA-256, row counts, synthetic flags), CSV uploads, and schema inspection. <em>Implemented &amp; Operational.</em></td></tr>
    <tr><td><strong>4. Data Quality Audit</strong><br><code>/data-quality</code></td><td><code>DataQualityPage.tsx</code><br><code>datasets.py</code></td><td><code>GET /datasets/{{id}}/quality</code><br><code>datasets</code></td><td>Audits missingness counts, data types, and variable readiness across panels. <em>Implemented &amp; Operational.</em></td></tr>
    <tr><td><strong>5. Maharashtra District Map</strong><br><code>/map</code></td><td><code>MaharashtraMapPage.tsx</code>, <code>MaharashtraMap.tsx</code><br><code>districts.py</code></td><td><code>GET /districts/geojson</code>, <code>GET /districts/map-layers</code><br><code>districts</code> + Panel CSV</td><td>Interactive Leaflet choropleth over 36 districts with CARTO Voyager basemap (<code>VITE_CARTO_API_KEY</code>) and multi-layer climate/policy overlays. <em>Implemented &amp; Operational.</em></td></tr>
    <tr><td><strong>6. District Explorer</strong><br><code>/districts</code></td><td><code>DistrictsPage.tsx</code><br><code>districts.py</code></td><td><code>GET /districts</code>, <code>GET /districts/{{id}}/timeseries</code><br><code>districts</code> + Panel CSV</td><td>Lists 36 districts with elevation, coastal flag, flood risk, and 2006–2025 climate time-series. <em>Implemented &amp; Operational.</em></td></tr>
    <tr><td><strong>7. Policy Registry</strong><br><code>/policies</code></td><td><code>PolicyManagerPage.tsx</code><br><code>policies.py</code></td><td><code>GET /policies</code>, <code>/timeline</code>, <code>/{{id}}/evidence</code>, <code>/budgets</code>, <code>/coverage</code>, <code>/causal-readiness</code><br><code>policies</code>, <code>policy_implementations</code></td><td>Tracks 34 Maharashtra policies (15 core + 19 enriched) with lifecycle status, separated budget fields, district coverage, and readiness validation. <em>Implemented &amp; Operational.</em></td></tr>
    <tr><td><strong>8. Policy Recommendations</strong><br><code>/recommendations</code></td><td><code>PolicyRecommendationsPage.tsx</code><br><code>recommendations.py</code>, <code>policy_insights.py</code></td><td><code>GET /recommendations/{{analysis_id}}</code><br><code>policy_recommendations</code></td><td>Synthesizes ATE, 95% CI, overlap, and refutation pass rates into <code>SUPPORT</code> / <code>FURTHER_EVALUATION</code> / <code>CAUTION</code> guidance aligned with SDG 13.1. <em>Implemented &amp; Operational.</em></td></tr>
    <tr><td><strong>9. Analysis Configuration</strong><br><code>/analysis</code></td><td><code>AnalysisConfigPage.tsx</code><br><code>causal.py</code>, <code>analysis_service.py</code></td><td><code>GET /analysis/readiness</code>, <code>POST /analysis/run</code><br><code>analysis_runs</code></td><td>Configures treatment (7 policy options), verified outcome, adjustment set, estimator, and refutations with pre-flight readiness checks. <em>Implemented &amp; Operational.</em></td></tr>
    <tr><td><strong>10. Analysis Results &amp; Treatment Effects</strong><br><code>/results</code>, <code>/effects</code></td><td><code>AnalysisResultsPage.tsx</code>, <code>TreatmentEffectsPage.tsx</code><br><code>causal.py</code></td><td><code>GET /analysis/{{run_id}}</code>, <code>GET /analysis/runs</code><br><code>analysis_runs</code>, <code>treatment_effects</code></td><td>Displays multi-estimator ATE/ATT estimates, SEs, 95% CIs, p-values, and overlap diagnostics. <em>Implemented &amp; Operational.</em></td></tr>
    <tr><td><strong>11. Heterogeneous Effects (CATE)</strong><br><code>/heterogeneity</code></td><td><code>HeterogeneousEffectsPage.tsx</code>, <code>CATEForestPlot.tsx</code><br><code>causal_forest.py</code></td><td><code>GET /analysis/{{run_id}}/district-effects</code><br><code>heterogeneous_effects</code></td><td>Visualizes district-level CATE estimates and confidence intervals from the X-Learner Causal Forest. <em>Implemented &amp; Operational.</em></td></tr>
    <tr><td><strong>12. DAG Builder</strong><br><code>/dag</code></td><td><code>DAGBuilderPage.tsx</code>, <code>DAGViewer.tsx</code><br><code>dag.py</code></td><td><code>GET /analysis/dag</code><br>(NetworkX Graph)</td><td>Interactive Structural Causal Model classifying confounders, mediators, effect modifiers, and colliders (<code>disaster_relief_allocation</code>). <em>Implemented &amp; Operational.</em></td></tr>
    <tr><td><strong>13. Counterfactual Simulator</strong><br><code>/counterfactual</code></td><td><code>CounterfactualSimulatorPage.tsx</code><br><code>counterfactual.py</code></td><td><code>POST /counterfactual/run</code><br><code>counterfactual_records</code></td><td>Simulates district-year what-if outcomes <code>Y(1)</code> vs <code>Y(0)</code> with &plusmn;15% bounded support extrapolation warnings. <em>Implemented &amp; Operational.</em></td></tr>
    <tr><td><strong>14. Robustness &amp; Refutations</strong><br><code>/robustness</code></td><td><code>RobustnessRefutationPage.tsx</code><br><code>battery.py</code></td><td><code>GET /analysis/{{run_id}}</code><br><code>robustness_records</code></td><td>Reports 4-pillar stress tests: Placebo Treatment, Random Common Cause, 80% Data Subset, and VanderWeele E-Value. <em>Implemented &amp; Operational.</em></td></tr>
    <tr><td><strong>15. Outcome Drivers</strong><br><code>/why</code></td><td><code>WhyFactorsPage.tsx</code><br><code>causal.py</code>, <code>model_evaluation_service.py</code></td><td><code>GET /analysis/factors</code><br>(Dynamic Random Forest)</td><td>Computes normalized predictive feature importances for selected treatment/outcome/district. Explicitly non-causal. <em>Implemented &amp; Operational.</em></td></tr>
    <tr><td><strong>16. Reports &amp; Generation</strong><br><code>/report</code></td><td><code>ReportsPage.tsx</code><br><code>reports.py</code>, <code>report_service.py</code></td><td><code>POST /reports/generate</code><br><code>analysis_runs</code> &amp; child tables</td><td>Generates structured 12-section policy evaluation reports with unit-aware metrics. <em>Implemented &amp; Operational.</em></td></tr>
    <tr><td><strong>17. Auth &amp; Settings</strong><br><code>/login</code>, <code>/signup</code>, <code>/settings</code></td><td><code>LoginPage.tsx</code>, <code>SignUpPage.tsx</code>, <code>SettingsPage.tsx</code><br><code>auth.py</code>, <code>auth_service.py</code></td><td><code>POST /auth/login</code>, <code>/signup</code>, <code>/register</code>, <code>GET /auth/me</code><br><code>users</code>, <code>audit_logs</code></td><td>JWT HS256 auth, bcrypt password hashing, theme/demo toggles. <em>Implemented &amp; Operational.</em></td></tr>
    <tr><td><strong>18. Internal Model Evaluation</strong><br>(Backend Only)</td><td><code>model_evaluation_service.py</code>, <code>evaluate_real_models.py</code></td><td><code>GET /analysis/model-evaluation</code> (internal)<br><code>artifacts/</code>, <code>results/</code></td><td>Trains &amp; evaluates LightGBM, Random Forest, Linear/Logistic models with temporal holdout &amp; GroupKFold. Public UI page removed in Phase 8. <em>Operational (Internal).</em></td></tr>
  </tbody>
</table>

<!-- CHAPTER 5 -->
<h2>5. Causal Inference &amp; Machine Learning Models (Theory, Code &amp; Viva Guide)</h2>

<div class="callout-warn">
  <strong>Viva Key Concept — Predictive ML vs. Causal Inference:</strong><br>
  <strong>Predictive ML</strong> answers <em>&ldquo;Given covariates X, what is the expected value of Y?&rdquo;</em> (<code>E[Y | X]</code>). High feature importance (e.g., coastal distance or elevation) only means a variable helps forecast <code>Y</code>.<br>
  <strong>Causal Inference</strong> answers <em>&ldquo;If we intervene to implement a policy T=1 instead of T=0 across Maharashtra districts, how much does Y change?&rdquo;</em> (<code>E[Y(1) - Y(0)]</code>), requiring backdoor confounding control, positivity/overlap, and refutation tests.
</div>

<h3>5.1 Causal Inference Models</h3>

<h4>1. Double Machine Learning (DML) — <code>DMLEstimator</code> (<code>causal_engine/estimators/dml.py</code>)</h4>
<ul>
  <li><strong>Purpose &amp; Intuition:</strong> Estimates the Average Treatment Effect (ATE) while using flexible non-parametric ML models to control for non-linear confounding without suffering from regularization bias.</li>
  <li><strong>Mathematical Equations (Partially Linear Regression, Chernozhukov et al. 2018):</strong>
    <div class="eq-box">
      Y = &theta;&middot;T + g(X) + &epsilon;, &nbsp;&nbsp; E[&epsilon; | T, X] = 0 &nbsp;&nbsp;|&nbsp;&nbsp; T = m(X) + &eta;, &nbsp;&nbsp; E[&eta; | X] = 0<br>
      Residuals (out-of-fold): &nbsp; Y&#771; = Y &minus; g&#770;(X), &nbsp;&nbsp; T&#771; = T &minus; m&#770;(X)<br>
      Neyman-Orthogonal Estimator: &nbsp; &theta;&#770; = (&Sigma; T&#771;<sub>i</sub> &middot; Y&#771;<sub>i</sub>) / (&Sigma; T&#771;<sub>i</sub>&sup2;)
    </div>
  </li>
  <li><strong>Implementation &amp; Hyperparameters:</strong> 5-fold cross-fitting (<code>KFold(n_splits=min(5, max(2, N//10)), shuffle=True, random_state=42)</code>); outcome nuisance <code>g(X)</code> uses <code>RandomForestRegressor(n_estimators=100, max_depth=6, min_samples_leaf=3)</code>; treatment nuisance <code>m(X)</code> uses <code>RandomForestClassifier(n_estimators=100, max_depth=5, min_samples_leaf=3)</code>; standard errors are clustered by <code>district_id</code> with small-sample <code>G/(G-1)</code> correction.</li>
  <li><strong>Maharashtra Example:</strong> To isolate the effect of <code>policy_treatment</code> on <code>groundwater_level_m</code>, DML first predicts expected groundwater and expected policy assignment from elevation, coastal proximity, area, flooded-area baseline, and Census population on 4 folds, then regresses the unexplained groundwater residual on the unexplained policy residual on the held-out fold.</li>
</ul>

<h4>2. Difference-in-Differences (DiD / TWFE) — <code>DiDEstimator</code> (<code>causal_engine/estimators/did.py</code>)</h4>
<ul>
  <li><strong>Purpose &amp; Intuition:</strong> Compares the change over time in treated districts against the simultaneous change over time in untreated comparison districts, removing permanent district differences (e.g., Konkan vs. Vidarbha geology) and statewide annual monsoon shocks.</li>
  <li><strong>Mathematical Equation:</strong>
    <div class="eq-box">
      Y<sub>it</sub> = &beta;&middot;(Treated<sub>i</sub> &times; Post<sub>t</sub>) + &alpha;<sub>i</sub> + &lambda;<sub>t</sub> + &gamma;&prime;X<sub>it</sub> + &epsilon;<sub>it</sub>
    </div>
  </li>
  <li><strong>Implementation:</strong> <code>statsmodels.api.OLS</code> with district fixed effects (<code>fe_dist_*</code>), year fixed effects (<code>fe_yr_*</code>), and district-clustered SEs. Includes <code>check_parallel_trends()</code>, which runs an event-study regression binned to <code>[-5, +5]</code> (omitting <code>k = -1</code>) and tests pre-treatment leads (<code>k &lt; -1</code>) via a joint Wald <em>F</em>-test.</li>
</ul>

<h4>3. Propensity Score Matching (PSM) — <code>PropensityEstimator.fit_psm</code> (<code>causal_engine/estimators/propensity.py</code>)</h4>
<ul>
  <li><strong>Purpose &amp; Intuition:</strong> Pairs each treated district-year observation with the most comparable untreated district-year observation having a similar probability of receiving policy treatment.</li>
  <li><strong>Implementation:</strong> Propensity score <code>e(X) = P(T=1|X)</code> fit via <code>LogisticRegression(max_iter=1000)</code> in <code>OverlapAnalyzer</code>; 1:1 nearest-neighbor matching (<code>sklearn.neighbors.NearestNeighbors</code>) with caliper <code>0.2 &times; SD(ps)</code>. Estimates the <strong>ATT</strong> (Average Treatment Effect on the Treated).</li>
</ul>

<h4>4. Inverse Probability Weighting (IPW) — <code>PropensityEstimator.fit_ipw</code> (<code>causal_engine/estimators/propensity.py</code>)</h4>
<ul>
  <li><strong>Mathematical Equation (Stabilized Hajek Estimator):</strong>
    <div class="eq-box">
      w<sub>i</sub> = P(T=1)/e&#770;(X<sub>i</sub>) &nbsp;if T<sub>i</sub>=1, &nbsp;&nbsp; (1 &minus; P(T=1))/(1 &minus; e&#770;(X<sub>i</sub>)) &nbsp;if T<sub>i</sub>=0<br>
      ATE&#770; = (&Sigma;<sub>T=1</sub> w<sub>i</sub>Y<sub>i</sub> / &Sigma;<sub>T=1</sub> w<sub>i</sub>) &minus; (&Sigma;<sub>T=0</sub> w<sub>i</sub>Y<sub>i</sub> / &Sigma;<sub>T=0</sub> w<sub>i</sub>)
    </div>
  </li>
  <li><strong>Implementation:</strong> Trims extreme propensity scores at the <code>1st</code> and <code>99th</code> percentiles, computes 200 bootstrap resamples for SEs, and reports Effective Sample Size (<code>ESS = (&Sigma;w)&sup2; / &Sigma;w&sup2;</code>).</li>
</ul>

<h4>5. Panel Fixed Effects OLS — <code>OLSEstimator</code> (<code>causal_engine/estimators/ols.py</code>)</h4>
<p>Linear regression benchmark <code>Y = &beta;T + &gamma;'X + &alpha;<sub>district</sub> + &delta;<sub>year</sub> + &epsilon;</code> fit via <code>statsmodels.OLS</code> with district-clustered SEs. Assumes linearity and no unmeasured time-varying confounding.</p>

<h4>6. Causal Forest / X-Learner CATE — <code>CausalForestEstimator</code> (<code>causal_engine/estimators/causal_forest.py</code>)</h4>
<ul>
  <li><strong>Important Code Finding:</strong> Although named <code>CausalForest_GRF</code>, the actual implementation in <code>causal_forest.py</code> is a two-stage <strong>X-Learner</strong> built with <code>sklearn.ensemble.RandomForestRegressor(n_estimators=150, max_depth=6, min_samples_leaf=4)</code> (not <code>econml.dml.CausalForestDML</code>).</li>
  <li><strong>Step-by-Step Procedure:</strong> (1) Fit propensity forest <code>e&#770;(X)</code> clipped to <code>[0.02, 0.98]</code>; (2) Fit separate outcome forests <code>&mu;&#770;<sub>0</sub>(X)</code> and <code>&mu;&#770;<sub>1</sub>(X)</code>; (3) Impute individual treatment effects <code>D<sub>1</sub> = Y<sub>1</sub> &minus; &mu;&#770;<sub>0</sub>(X<sub>1</sub>)</code> and <code>D<sub>0</sub> = &mu;&#770;<sub>1</sub>(X<sub>0</sub>) &minus; Y<sub>0</sub></code>; (4) Fit CATE forests <code>&tau;&#770;<sub>1</sub>(X)</code> and <code>&tau;&#770;<sub>0</sub>(X)</code>; (5) Combine via <code>&tau;&#770;(X) = e&#770;(X)&tau;&#770;<sub>0</sub>(X) + (1 &minus; e&#770;(X))&tau;&#770;<sub>1</sub>(X)</code> and aggregate by district.</li>
</ul>

<h3>5.2 Predictive Machine Learning Models (<code>backend/app/services/model_evaluation_service.py</code>)</h3>
<ul>
  <li><strong>LightGBM (<code>LGBMRegressor</code>, <code>LGBMClassifier</code>):</strong> <code>n_estimators=120, max_depth=4, learning_rate=0.05, num_leaves=15, min_child_samples=10</code>. Used in <code>run_predictive_evaluation_v2()</code> with median imputation, temporal holdout (last ~20% of years), and 5-fold <code>GroupKFold(district_id)</code>.</li>
  <li><strong>Random Forest (<code>RandomForestRegressor</code>, <code>RandomForestClassifier</code>):</strong> <code>n_estimators=150, max_depth=6, min_samples_leaf=3</code> in v2 evaluation (<code>n_estimators=100</code> in legacy v1 / dynamic <code>/factors</code>).</li>
  <li><strong>Linear &amp; Logistic Regression:</strong> <code>StandardScaler</code> + <code>LinearRegression()</code> / <code>LogisticRegression(max_iter=1000)</code> serving as interpretable linear baselines.</li>
</ul>

<!-- CHAPTER 6 -->
<h2>6. Verified Experimental Results &amp; Diagnostics</h2>

<h3>6.1 V2.0.0 Causal Results: <code>policy_treatment &rarr; groundwater_level_m</code></h3>
<p>Extracted verbatim from <code>artifacts/causal_results/causal_policy_treatment_groundwater_level_m_20261201_181057_e0885a.json</code> (<code>dataset_version = "2.0.0"</code>, <code>is_synthetic = false</code>, <code>n = 510</code> [237 treated, 273 control], 6 geographic/census confounders).</p>

<table>
  <thead>
    <tr><th>Estimator</th><th>ATE / ATT (m)</th><th>Std. Error</th><th>95% CI</th><th>p-value</th><th>Sample (n)</th><th>Interpretation</th></tr>
  </thead>
  <tbody>
    <tr><td><strong>DML (Random Forest)</strong></td><td><code>+0.1098</code></td><td><code>0.1574</code></td><td><code>[-0.1988, 0.4183]</code></td><td><code>0.48561</code></td><td>510</td><td>Not Significant (CI spans 0)</td></tr>
    <tr><td><strong>DiD (Two-Way FE)</strong></td><td><code>+0.0303</code></td><td><code>0.1904</code></td><td><code>[-0.3429, 0.4035]</code></td><td><code>0.87369</code></td><td>510</td><td>Not Significant (CI spans 0)</td></tr>
    <tr><td><strong>Panel FE OLS</strong></td><td><code>+0.0303</code></td><td><code>0.1904</code></td><td><code>[-0.3429, 0.4035]</code></td><td><code>0.87369</code></td><td>510</td><td>Not Significant (identical to TWFE)</td></tr>
    <tr><td><strong>PSM (1:1 Caliper, ATT)</strong></td><td><code>+0.0654</code></td><td><code>0.1013</code></td><td><code>[-0.1332, 0.2639]</code></td><td><code>0.51879</code></td><td>474</td><td>Not Significant (36 unmatched)</td></tr>
    <tr><td><strong>Causal Forest (X-Learner)</strong></td><td><code>+0.0752</code></td><td><code>0.0301</code></td><td><code>[0.0162, 0.1343]</code></td><td><code>0.01256</code></td><td>510</td><td>Significant (narrow tree-var SE)</td></tr>
    <tr><td><strong>IPW (Stabilized)</strong></td><td><code>+0.7634</code></td><td><code>0.1999</code></td><td><code>[0.3715, 1.1552]</code></td><td><code>0.00013</code></td><td>510</td><td><strong>Divergent Outlier</strong> (see 6.2)</td></tr>
  </tbody>
</table>

<div class="fig-block">
  <img src="{fig2}" alt="V2.0.0 Causal Estimator Comparison"/>
  <div class="fig-cap">Figure 6.1: Forest plot of all 6 causal estimators on Panel <code>v2.0.0</code> (<code>policy_treatment &rarr; groundwater_level_m</code>).</div>
</div>

<h3>6.2 Investigation: Why IPW (<code>+0.7634 m</code>) Diverges from DML, DiD, PSM, and OLS</h3>
<ol>
  <li><strong>Absence of Outcome Modeling &amp; Two-Way Fixed Effects:</strong> IPW computes a weighted difference of raw groundwater levels without an outcome regression <code>g(X)</code> (unlike DML) and without district/year fixed effects <code>&alpha;<sub>i</sub> + &lambda;<sub>t</sub></code> (unlike DiD and Panel FE OLS).</li>
  <li><strong>Secular Time-Trend Confounding:</strong> Policy implementation concentrates in 2015–2021 while <code>year</code> is excluded from the propensity adjustment set, so weighted means absorb multi-year hydro-climatic shifts.</li>
  <li><strong>Weighting &amp; Balance Sensitivity:</strong> With the DAG backdoor set, propensity scores span <code>[0.0670, 0.8163]</code> with <code>7</code> trimmed rows, <code>max_smd_after = 0.1798</code> (moderate residual imbalance), and <code>ESS = 417.11 / 510</code> (194.71 treated, 222.40 control). Inverse weights amplify outcome differences in poorly balanced strata.</li>
</ol>

<div class="fig-block">
  <img src="{fig3}" alt="Propensity Score Overlap and Covariate Balance"/>
  <div class="fig-cap">Figure 6.2: Propensity score common support and Standardized Mean Difference (SMD) balance from <code>causal_diagnostics/...e0885a.json</code>.</div>
</div>

<h3>6.3 Refutation Battery Results (V2.0.0 Groundwater)</h3>
<table>
  <thead>
    <tr><th>Refutation Test</th><th>Status</th><th>Original &rarr; Refuted</th><th>Details / Interpretation</th></tr>
  </thead>
  <tbody>
    <tr><td>Placebo Treatment Refutation</td><td><strong>PASS</strong></td><td><code>0.1098 &rarr; -0.0071</code></td><td>Permuted treatment collapses effect to near zero (<code>p = 0.0</code>).</td></tr>
    <tr><td>Data Subset Sensitivity (80%)</td><td><strong>PASS</strong></td><td><code>0.1098 &rarr; 0.1071</code></td><td>Mean across 4 random 80% subsamples closely matches full sample.</td></tr>
    <tr><td>Random Common Cause Addition</td><td><strong>WARNING</strong></td><td><code>0.1098 &rarr; 0.2128</code></td><td><code>93.72%</code> relative shift; indicates sensitivity to adjustment set size.</td></tr>
    <tr><td>VanderWeele E-Value Sensitivity</td><td><strong>FAIL</strong></td><td><code>E = 1.28</code></td><td>An unmeasured confounder with RR &ge; 1.28 to both T and Y can nullify the effect.</td></tr>
  </tbody>
</table>

<h3>6.4 V2.0.0 Predictive Machine Learning Results (<code>artifacts/metrics/*.json</code>)</h3>
<table>
  <thead>
    <tr><th>Target &amp; Task</th><th>Valid / Train / Test</th><th>Best Model</th><th>Temporal Holdout Metrics</th><th>5-Fold GroupKFold</th></tr>
  </thead>
  <tbody>
    <tr><td><code>groundwater_level_m</code> (Reg.)</td><td>510 / 408 / 102</td><td><code>lightgbm_regressor</code></td><td>Test R&sup2; = <code>0.3984</code>, RMSE = <code>1.6134 m</code>, MAE = <code>1.3372 m</code></td><td>R&sup2; = <code>0.2211 &plusmn; 0.2465</code></td></tr>
    <tr><td><code>wris_actual_rainfall_mm</code> (Reg.)</td><td>374 / 272 / 102</td><td><code>random_forest_regressor</code> / <code>lightgbm</code></td><td>LightGBM R&sup2; = <code>-0.0972</code>, RMSE = <code>2468.12 mm</code></td><td>LightGBM R&sup2; = <code>0.6066 &plusmn; 0.0875</code></td></tr>
    <tr><td><code>extreme_rainfall_events</code> (Reg.)</td><td>238 / 108 / 130</td><td><code>random_forest_regressor</code></td><td>Test R&sup2; = <code>-0.0915</code>, MAE = <code>8.8196 days</code>, RMSE = <code>14.5115 days</code></td><td>R&sup2; = <code>-0.0952 &plusmn; 0.4801</code></td></tr>
    <tr><td><code>extreme_rainfall_events</code> (Cls.)</td><td>238 / 108 / 130</td><td><code>random_forest_classifier</code></td><td>Acc = <code>0.6154</code>, F1 = <code>0.4898</code>, ROC-AUC = <code>0.6386</code>, PR-AUC = <code>0.7386</code></td><td>ROC-AUC = <code>0.7797 &plusmn; 0.1339</code></td></tr>
  </tbody>
</table>

<div class="fig-block">
  <img src="{fig4}" alt="Predictive Model Performance Comparison"/>
  <div class="fig-cap">Figure 6.3: V2.0.0 predictive regression generalization (Temporal Holdout vs. GroupKFold) and extreme rainfall classification metrics.</div>
</div>

<h3>6.5 Legacy (<code>v1</code>) and Synthetic Demo Reference Outputs</h3>
<p><strong>Legacy v1 (<code>results/real_model_evaluation.json</code>, 2026-09-20):</strong> Evaluated on <code>master_district_year_panel.csv</code> (derived <code>flood_damage_crore</code>): RF Test R&sup2; = <code>0.8381</code>, RF Classifier ROC-AUC = <code>0.9915</code>, DML ATE = <code>-47.2214</code> (<code>p = 0.02116</code>). <strong>Synthetic Demo (<code>...7bbb35.json</code>):</strong> DML ATE = <code>-58.4933</code> (<code>p = 0.0</code>, <code>is_synthetic = true</code>). Neither represents verified <code>v2.0.0</code> flood-damage observations.</p>

<!-- CHAPTER 7 -->
<h2>7. Model Comparison Matrix</h2>
<table>
  <thead>
    <tr><th>Model</th><th>Category</th><th>Purpose</th><th>Input</th><th>Output</th><th>Main Assumption</th><th>Evaluation</th></tr>
  </thead>
  <tbody>
    <tr><td><strong>DML</strong></td><td>Causal</td><td>Estimate policy ATE</td><td>T, Y, X</td><td>ATE, SE, 95% CI, p</td><td>Unconfoundedness, orthogonality</td><td>Clustered SE, CI, Refutations</td></tr>
    <tr><td><strong>DiD (TWFE)</strong></td><td>Causal</td><td>Compare changes over time</td><td>T<sub>it</sub>, Y<sub>it</sub>, &alpha;<sub>i</sub>, &lambda;<sub>t</sub>, X<sub>it</sub></td><td>Policy effect &beta;&#770;</td><td>Parallel trends</td><td>Wald pre-trend F-test, CI, p</td></tr>
    <tr><td><strong>PSM</strong></td><td>Causal</td><td>Match comparable units</td><td>T, Y, X</td><td>ATT (matched pairs)</td><td>Conditional exchangeability, overlap</td><td>SMD balance, CI, p</td></tr>
    <tr><td><strong>IPW</strong></td><td>Causal</td><td>Reweight by propensity</td><td>T, Y, e&#770;(X)</td><td>ATE</td><td>Positivity &amp; propensity spec.</td><td>ESS, SMD balance, Bootstrap CI</td></tr>
    <tr><td><strong>Panel FE OLS</strong></td><td>Causal</td><td>Linear panel benchmark</td><td>T, Y, X, &alpha;<sub>i</sub>, &lambda;<sub>t</sub></td><td>ATE</td><td>Linearity &amp; strict exogeneity</td><td>R&sup2;, Clustered SE, p</td></tr>
    <tr><td><strong>Causal Forest (X-Learner)</strong></td><td>Causal</td><td>Heterogeneous effects</td><td>T, Y, X, district</td><td>District CATE &amp; ATE</td><td>Unconfoundedness &amp; overlap</td><td>Tree variance SE, CATE CI</td></tr>
    <tr><td><strong>Random Forest</strong></td><td>Predictive</td><td>Predict outcomes / extremes</td><td>Features X</td><td>Y&#770; or P(Y=1|X)</td><td>Temporal / spatial stability</td><td>R&sup2;, MAE, RMSE, F1, ROC/PR-AUC</td></tr>
    <tr><td><strong>LightGBM</strong></td><td>Predictive</td><td>Gradient-boosted prediction</td><td>Features X</td><td>Y&#770; or P(Y=1|X)</td><td>Generalization across folds</td><td>R&sup2;, MAE, RMSE, GroupKFold</td></tr>
  </tbody>
</table>

<!-- CHAPTER 8 -->
<h2>8. Testing, Validation &amp; Quality Assurance</h2>
<ul>
  <li><strong>Automated Test Suite (<code>pytest -q</code>):</strong> <strong>58 passed</strong>, 1 deprecation warning (<code>starlette.testclient</code>). Covers API contracts, JWT auth, Phase 6 policy readiness, Phase 7 map layers, Phase 8 unit formatting &amp; routing, DAG backdoor validation, overlap diagnostics, estimators, counterfactual support checks, refutation battery, and real data pipeline integrity.</li>
  <li><strong>Frontend Typecheck &amp; Production Build (<code>npx tsc --noEmit &amp;&amp; npm run build</code>):</strong> Passed with 0 TypeScript errors; Vite compiled 1,638 modules cleanly.</li>
  <li><strong>Live Database &amp; API Smoke Check:</strong> PostgreSQL <code>cafe_mh</code> verified with <code>36</code> districts, <code>11</code> datasets, <code>34</code> policies, <code>48</code> users; <code>GET /api/v1/policies</code> and <code>GET /api/v1/analysis/latest</code> returned HTTP <code>200</code>.</li>
</ul>

<!-- CHAPTER 9 -->
<h2>9. Honest Limitations &amp; Future Scope</h2>
<ol>
  <li><strong>Missing Verified Flood-Damage Ledger (0/720 in v2.0.0):</strong> Economic flood-loss estimation is blocked until official district-year damage records are digitized.</li>
  <li><strong>Hydrological Sparsity:</strong> River discharge covers only <code>19/36</code> districts (<code>92/720</code> rows); WRIS rainfall ends in 2021 (<code>374/720</code>); groundwater ends in 2021 (<code>510/720</code>).</li>
  <li><strong>Aggregate Treatment &amp; Unobserved Confounding:</strong> Binary <code>policy_treatment</code> pools heterogeneous schemes; E-Value <code>1.28</code> shows vulnerability to unmeasured confounders (e.g., reservoir releases, local pumping).</li>
  <li><strong>Predictive Temporal Instability:</strong> Negative temporal test R&sup2; on rainfall (<code>-0.0972</code>) and extreme rainfall (<code>-0.0915</code>) reflects inter-annual monsoon volatility.</li>
  <li><strong>Future Work:</strong> Digitize SDMA/NDRF district-year flood loss tables; integrate taluka-level work-order dates for staggered Callaway–Sant'Anna DiD; migrate <code>CausalForestEstimator</code> to honest <code>econml.dml.CausalForestDML</code>.</li>
</ol>

</body>
</html>
"""


def main():
    md_text = build_markdown()
    MD_PATH.write_text(md_text, encoding="utf-8")
    print(f"Wrote Markdown: {MD_PATH}")

    html_text = build_html(md_text)
    HTML_PATH.write_text(html_text, encoding="utf-8")
    print(f"Wrote HTML: {HTML_PATH}")

    cmd = [
        str(CHROME_EXE),
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        f"--print-to-pdf={PDF_PATH}",
        HTML_PATH.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Chrome PDF generation failed: {res.stderr}")
    print(f"Generated PDF: {PDF_PATH} ({PDF_PATH.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()

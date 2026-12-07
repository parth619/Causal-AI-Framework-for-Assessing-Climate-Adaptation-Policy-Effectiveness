# Hi, I'm Parth Parkhi 👋

🎓 **B.Tech Computer Science & Engineering** | **Symbiosis Institute of Technology, Nagpur** (2026–27)  
🔬 Focusing on **Causal AI**, **Machine Learning**, **Full-Stack Engineering**, and **Geospatial Data Science**

---

## 🌟 Featured Project: CAFE-MH
**Causal AI Framework for Assessing Climate Adaptation Policy Effectiveness in Maharashtra**

🔗 **[View Repository](https://github.com/parth619/Causal-AI-Framework-for-Assessing-Climate-Adaptation-Policy-Effectiveness)**

A full-stack quasi-experimental causal inference and geospatial intelligence platform evaluating climate adaptation and flood-mitigation policies across all **36 districts of Maharashtra (2006–2025, 720 district-year observations)**.

### What It Does
- **Causal Policy Evaluation (Beyond Correlation):** Estimates Average Treatment Effects (ATE/ATT) and district-level Conditional Average Treatment Effects (CATE) using **Double Machine Learning (DML)**, **Difference-in-Differences (TWFE + Parallel Trends Wald Test)**, **Propensity Score Matching (PSM)**, **Stabilized IPW**, **Panel Fixed Effects OLS**, and an **X-Learner Causal Forest**.
- **Structural Causal Identification & Stress Testing:** NetworkX **Causal DAG** backdoor adjustment, propensity overlap & SMD covariate balance diagnostics, bounded-support **Counterfactual Simulator**, and a 4-pillar **Refutation Battery** (Placebo Treatment, Random Common Cause, 80% Data Subset, and VanderWeele E-Value).
- **36-District Geospatial Intelligence:** Interactive **Leaflet + CARTO** choropleth mapping for observed India-WRIS rainfall & groundwater, WRD/CWC river discharge, static flooded-area baselines, and verified policy coverage.
- **Scientific Data Integrity:** Strict separation between real observed data (`maharashtra_analytical_panel_v2.csv`), derived legacy panels, and synthetic demo mode — unverified variables (such as monetary flood damage) are explicitly flagged rather than fabricated.

### Tech Stack
- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Leaflet (`react-leaflet`), Plotly
- **Backend:** FastAPI, Pydantic v2, SQLAlchemy, Alembic, JWT Authentication
- **Database:** PostgreSQL (`cafe_mh`, 11 relational tables)
- **Causal & ML:** `scikit-learn`, `statsmodels`, `scipy`, `networkx`, `dowhy`, `econml`, `lightgbm`
- **DevOps & Testing:** Docker, Nginx, `pytest` (58 passing tests)

---

## 🛠️ Skills & Tools

**Languages:** Python, TypeScript, JavaScript, SQL  
**ML & Causal AI:** Double Machine Learning, Difference-in-Differences, Propensity Score Methods, LightGBM, Random Forest, scikit-learn, statsmodels  
**Web & Databases:** FastAPI, React, Tailwind CSS, PostgreSQL, SQLAlchemy, Alembic  
**Geospatial & Visualization:** Leaflet, GeoJSON, Plotly, Matplotlib

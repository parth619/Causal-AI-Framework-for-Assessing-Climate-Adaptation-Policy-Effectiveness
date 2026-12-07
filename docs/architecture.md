# CAFE-MH System Architecture

## Overview
**CAFE-MH** (Causal AI Framework for Assessing Flood Adaptation Policy Effectiveness in Maharashtra) is built with a strictly decoupled, modular architecture adhering to Clean Architecture principles.

```
┌─────────────────────────────────────────────────────────────┐
│                    REACT TYPESCRIPT UI                      │
│   (Choropleth GIS, DAG Viewer, Simulator, CATE Forest Plot) │
└──────────────────────────────┬──────────────────────────────┘
                               │ HTTP / JSON API (REST)
┌──────────────────────────────▼──────────────────────────────┐
│                    FASTAPI BACKEND ENGINE                   │
│   - JWT Auth & RBAC         - Asynchronous Job Runner       │
│   - Pydantic v2 Validation  - Scientific Report Generator   │
└──────────────┬──────────────────────────────┬───────────────┘
               │                              │
┌──────────────▼──────────────┐┌──────────────▼───────────────┐
│     POSTGRESQL / SQLITE     ││     CAUSAL RESEARCH ENGINE   │
│  - 36 Districts Registry    ││  - DAG Backdoor Identifier   │
│  - Master Panel Data        ││  - Double ML (Chernozhukov)  │
│  - Analysis Runs & CATE     ││  - Causal Forest (GRF CATE)  │
│  - Counterfactual Scenarios ││  - DiD & Propensity (IPW)    │
│  - Audit Logs & Provenance  ││  - 4-Pillar Refutation Suite │
└─────────────────────────────┘└──────────────────────────────┘
```

---

## Directory Structure
- `backend/app/`: FastAPI application containing `core/`, `models/`, `schemas/`, `services/`, `repositories/`, and `api/v1/endpoints/`.
- `causal_engine/`: Standalone scientific causal inference package containing estimators, DAG graph logic, overlap diagnostics, and refutation battery.
- `frontend/`: React 18 + Vite + TypeScript + Tailwind CSS dashboard with Leaflet GIS choropleth and interactive analytics.
- `data/`: `raw/`, `interim/`, `processed/`, `metadata/`, `geojson/` with strict data immutability and provenance tracking.
- `notebooks/`: 14 reproducible Jupyter research notebooks.
- `docs/`: Comprehensive academic and engineering documentation.

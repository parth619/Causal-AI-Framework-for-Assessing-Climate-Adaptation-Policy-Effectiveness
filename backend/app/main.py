"""
CAFE-MH FastAPI Application Entrypoint
Causal AI Framework for Assessing Flood Adaptation Policy Effectiveness in Maharashtra
"""

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from sqlalchemy.orm import Session
from pathlib import Path
import time

from backend.app.core.config import settings
from backend.app.models.database import Base, engine, get_db
from backend.app.api.v1.router import api_router
from backend.app.api.v1.endpoints.districts import seed_districts_if_empty
from backend.app.api.v1.endpoints.datasets import seed_datasets_if_empty
from backend.app.api.v1.endpoints.policies import seed_policies_from_inventory
from backend.app.services.auth_service import AuthService

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Ensure Database Schema & Authoritative Seeds are present
    Base.metadata.create_all(bind=engine)
    
    # Initialize directory storage
    Path("data/raw").mkdir(parents=True, exist_ok=True)
    Path("data/processed").mkdir(parents=True, exist_ok=True)
    Path("data/geojson").mkdir(parents=True, exist_ok=True)
    Path("reports").mkdir(parents=True, exist_ok=True)
    
    # Generate real master panel if not generated
    if not Path("data/processed/master_district_year_panel.csv").exists():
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
        
    # Database seeding
    db: Session = next(get_db())
    try:
        seed_districts_if_empty(db)
        seed_datasets_if_empty(db)
        seed_policies_from_inventory(db)
        AuthService.seed_default_user_if_missing(db)  # Seeds default researcher
    finally:
        db.close()
        
    yield
    # Shutdown

app = FastAPI(
    title="CAFE-MH API",
    description="Causal AI Framework for Assessing Flood Adaptation Policy Effectiveness in Maharashtra",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API v1
app.include_router(api_router, prefix="/api/v1")

@app.get("/api/health", tags=["Health"])
@app.get("/api/v1/health", tags=["Health"])
def health_check():
    from backend.app.models.database import check_db_connection
    db_status = check_db_connection()
    return {
        "status": "ok" if db_status.get("database_connected") else "error",
        "database": db_status.get("database", "unknown"),
        "database_connected": db_status.get("database_connected", False),
        "database_target": db_status.get("database_target", "unknown"),
        "system": "CAFE-MH Causal AI Framework",
        "jurisdiction": "Maharashtra, India (36 Districts)",
        "version": "1.0.0",
        "sdg": "SDG 13 - Climate Action (Target 13.1)",
        "timestamp": time.time(),
        "error": db_status.get("error")
    }

@app.get("/", tags=["Root"])
def root():
    return {
        "project": "CAFE-MH",
        "title": "Causal AI Framework for Assessing Flood Adaptation Policy Effectiveness in Maharashtra",
        "documentation": "/api/docs",
        "status": "operational"
    }

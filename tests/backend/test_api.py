"""
Integration Tests for FastAPI Backend Endpoints
"""

import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.models.database import Base, engine, SessionLocal
from backend.app.api.v1.endpoints.districts import seed_districts_if_empty
from backend.app.api.v1.endpoints.datasets import seed_datasets_if_empty
from backend.app.api.v1.endpoints.policies import seed_policies_if_empty
from backend.app.services.auth_service import AuthService

@pytest.fixture(scope="module", autouse=True)
def initialize_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_districts_if_empty(db)
        seed_datasets_if_empty(db)
        seed_policies_if_empty(db)
        AuthService.seed_default_user_if_missing(db)
    finally:
        db.close()

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c

@pytest.fixture(scope="module")
def auth_headers(client):
    res = client.post("/api/v1/auth/login", json={
        "email": "researcher@cafe-mh.gov.in",
        "password": "Research@2026"
    })
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_health_endpoint(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ["ok", "healthy"]
    assert data.get("database_connected") is True
    assert "Maharashtra" in data["jurisdiction"]

def test_districts_endpoint(client):
    response = client.get("/api/v1/districts")
    assert response.status_code == 200
    districts = response.json()
    assert len(districts) == 36

def test_geojson_endpoint(client):
    response = client.get("/api/v1/districts/geojson")
    assert response.status_code == 200
    geo = response.json()
    assert geo["type"] == "FeatureCollection"
    assert len(geo["features"]) == 36

def test_datasets_endpoint(client):
    response = client.get("/api/v1/datasets")
    assert response.status_code == 200
    datasets = response.json()
    assert len(datasets) >= 2

def test_policies_endpoint(client):
    response = client.get("/api/v1/policies")
    assert response.status_code == 200
    policies = response.json()
    assert len(policies) >= 3

def test_dag_endpoint(client):
    response = client.get("/api/v1/analysis/dag")
    assert response.status_code == 200
    dag = response.json()
    assert "nodes" in dag
    assert "edges" in dag
    assert len(dag["adjustment_set"]) > 0

def test_causal_analysis_run_real(client, auth_headers):
    payload = {
        "treatment_variable": "irrigation_infrastructure_high",
        "outcome_variable": "max_24h_rainfall_mm",
        "estimator": "dml",
        "run_refutations": False,
        "is_demo_mode": False
    }
    response = client.post("/api/v1/analysis/run", json=payload, headers=auth_headers)
    assert response.status_code == 200
    result = response.json()
    assert "run_id" in result
    assert result["is_synthetic"] is False
    assert result["status"] == "COMPLETED"
    assert result["estimate_value"] is not None

def test_causal_analysis_run_demo(client, auth_headers):
    payload = {
        "treatment_variable": "policy_treatment",
        "outcome_variable": "flood_damage",
        "estimator": "dml",
        "run_refutations": False,
        "is_demo_mode": True
    }
    response = client.post("/api/v1/analysis/run", json=payload, headers=auth_headers)
    assert response.status_code == 200
    result = response.json()
    assert "run_id" in result
    assert result["is_synthetic"] is True
    assert result["status"] == "COMPLETED"

def test_causal_analysis_missing_variables_validation(client, auth_headers):
    payload = {
        "treatment_variable": "non_existent_policy_var",
        "outcome_variable": "max_24h_rainfall_mm",
        "estimator": "dml",
        "run_refutations": False,
        "is_demo_mode": False
    }
    response = client.post("/api/v1/analysis/run", json=payload, headers=auth_headers)
    assert response.status_code == 422
    data = response.json()
    assert "Real causal analysis cannot be estimated" in data["detail"]
    assert "non_existent_policy_var" in data["detail"]

def test_counterfactual_run(client):
    payload = {
        "district_id": "MH_KOL",
        "target_year": 2024,
        "simulated_treatment": 0
    }
    response = client.post("/api/v1/counterfactual/run", json=payload)
    assert response.status_code == 200
    res = response.json()
    assert res["district_id"] == "MH_KOL"
    assert "counterfactual_outcome" in res

def test_model_evaluation_endpoint(client):
    response = client.get("/api/v1/analysis/model-evaluation?treatment_variable=policy_treatment&outcome_variable=flood_damage_crore")
    assert response.status_code == 200
    data = response.json()
    assert "models_evaluated" in data
    assert "random_forest" in data["models_evaluated"]
    assert "double_machine_learning" in data["models_evaluated"]
    assert "difference_in_differences" in data["models_evaluated"]
    assert "causal_forest" in data["models_evaluated"]
    rf = data["models_evaluated"]["random_forest"]
    assert "r_squared" in rf["metrics"]
    assert "mae" in rf["metrics"]
    assert "rmse" in rf["metrics"]
    assert "cross_validation" in rf["metrics"]

def test_dynamic_factors_endpoint(client):
    # Test Policy 1: Combined policy treatment
    res1 = client.get("/api/v1/analysis/factors?treatment_variable=policy_treatment&outcome_variable=flood_damage_crore")
    assert res1.status_code == 200
    d1 = res1.json()
    assert d1["status"] == "success"
    assert len(d1["factors"]) > 0
    # Factors should sum to approximately 100%
    total_pct1 = sum(f["importance_pct"] for f in d1["factors"])
    assert 99.9 <= total_pct1 <= 100.1

    # Test Policy 2: Jalyukta Shivar
    res2 = client.get("/api/v1/analysis/factors?treatment_variable=jalyukta_shivar_active&outcome_variable=flood_damage_crore")
    assert res2.status_code == 200
    d2 = res2.json()
    assert d2["status"] == "success"

    # Test Outcome Change: Extreme rainfall events
    res3 = client.get("/api/v1/analysis/factors?treatment_variable=policy_treatment&outcome_variable=extreme_rainfall_events")
    assert res3.status_code == 200
    d3 = res3.json()
    assert d3["status"] == "success"
    # Top factor for extreme rainfall events is rainfall anomaly, distinct from flood damage
    assert d3["top_factor"] != d1["top_factor"] or d3["factors"][0]["importance_pct"] != d1["factors"][0]["importance_pct"]



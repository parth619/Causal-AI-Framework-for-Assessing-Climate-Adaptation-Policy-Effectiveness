"""
Phase 6 Policy Registry & Policy Intelligence Tests:
- Policy CRUD, lifecycle validation, verification validation
- Budget separation, district coverage, timeline, evidence
- Search & filtering
- Causal treatment readiness gating
"""

from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_list_policies_and_filters():
    r = client.get("/api/v1/policies")
    assert r.status_code == 200
    data = r.json()
    assert len(data) >= 15

    # Filter by status=Announced (e.g. Mumbai Sponge City)
    r_ann = client.get("/api/v1/policies", params={"status": "Announced"})
    assert r_ann.status_code == 200
    for item in r_ann.json():
        assert item["lifecycle_status"] == "Announced"

    # Search by query
    r_q = client.get("/api/v1/policies", params={"q": "BRIMSTOWAD"})
    assert r_q.status_code == 200
    assert len(r_q.json()) >= 1


def test_policy_timeline_evidence_budgets_coverage():
    r_tl = client.get("/api/v1/policies/timeline")
    assert r_tl.status_code == 200
    tl = r_tl.json()
    assert "Implemented" in tl and "Completed" in tl and "Announced" in tl

    policies = client.get("/api/v1/policies").json()
    pid = policies[0]["id"]

    assert client.get(f"/api/v1/policies/{pid}/evidence").status_code == 200
    b = client.get(f"/api/v1/policies/{pid}/budgets")
    assert b.status_code == 200
    assert "approved_budget_crore" in b.json()
    assert "actual_expenditure_crore" in b.json()
    assert client.get(f"/api/v1/policies/{pid}/coverage").status_code == 200


def test_policy_crud_validation_and_causal_readiness():
    # Invalid lifecycle status -> 422
    bad = client.post("/api/v1/policies", json={
        "policy_name": "Invalid Status Test Policy",
        "policy_type": "Test",
        "lead_agency": "WRD",
        "start_year": 2025,
        "lifecycle_status": "FakeStatus",
    })
    assert bad.status_code == 422

    # Announced policy must NOT be causal treatment ready
    ann_list = client.get("/api/v1/policies", params={"status": "Announced"}).json()
    if ann_list:
        cr = client.get(f"/api/v1/policies/{ann_list[0]['id']}/causal-readiness")
        assert cr.status_code == 200
        assert cr.json()["causal_treatment_ready"] is False
        assert cr.json()["status"] == "NOT_ELIGIBLE_FOR_CAUSAL_TREATMENT"

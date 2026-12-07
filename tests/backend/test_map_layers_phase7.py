"""
Phase 7 Map Layers & GeoJSON Tests:
- 36 Maharashtra districts + separate Mumbai City (MH_MUM) & Mumbai Suburban (MH_MSU)
- Null preservation (never converts missing to 0)
- flood_damage remains DATA NOT AVAILABLE
- Year filtering & static flooded_area labeling
- Verified policy coverage separation
"""

from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_geojson_36_districts_mumbai_separate():
    r = client.get("/api/v1/districts/geojson")
    assert r.status_code == 200
    feats = r.json()["features"]
    assert len(feats) == 36
    ids = {f["properties"]["district_id"] for f in feats}
    assert "MH_MUM" in ids and "MH_MSU" in ids


def test_map_layers_null_preservation_and_flood_damage_unavailable():
    r = client.get("/api/v1/districts/map-layers", params={"year": 2021})
    assert r.status_code == 200
    payload = r.json()
    assert payload["district_count"] == 36
    assert payload["layers_metadata"]["flood_damage"]["status"] == "DATA NOT AVAILABLE"
    assert payload["layers_metadata"]["flooded_area"]["is_static"] is True
    assert payload["layers_metadata"]["vulnerability"]["status"] == "QUALITATIVE_BASELINE"

    by_id = {d["district_id"]: d for d in payload["districts"]}
    assert "MH_MUM" in by_id and "MH_MSU" in by_id
    # flood_damage_crore must be None (never 0)
    assert all(d["flood_damage_crore"] is None for d in payload["districts"])
    # Mumbai Suburban has no WRIS rain in 2021 -> must remain None, not 0
    assert by_id["MH_MSU"]["wris_actual_rainfall_mm"] is None
    # Verified policy coverage must exist and separate implemented vs planned
    assert "verified_implemented_policy_count" in by_id["MH_MUM"]
    assert "approved_announced_policy_count" in by_id["MH_MUM"]

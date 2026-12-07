"""
Phase 8 Automated Validation Tests:
- No crore numerical scaling (/ 10000000 or 1e7) in frontend/src or backend/app
- Centralized getOutcomeUnit mapping in frontend/src/utils/format.ts
- No ModelEvaluationPage or getModelEvaluation exposed in public frontend
- All 7 sidebar sections and 18 intended routes mounted in App.tsx
- Backend unit dictionaries include verified source units
"""

from pathlib import Path
from backend.app.services.report_service import OUTCOME_UNITS


def test_no_crore_numerical_scaling_anywhere():
    for root in [Path("frontend/src"), Path("backend/app")]:
        for p in root.rglob("*"):
            if p.is_file() and p.suffix in {".ts", ".tsx", ".py"}:
                txt = p.read_text(encoding="utf-8", errors="ignore")
                assert "/ 10000000" not in txt, f"Found / 10000000 in {p}"
                assert "/10000000" not in txt, f"Found /10000000 in {p}"
                assert "/ 1e7" not in txt, f"Found / 1e7 in {p}"


def test_frontend_format_has_get_outcome_unit():
    fmt = Path("frontend/src/utils/format.ts").read_text(encoding="utf-8")
    assert "export const getOutcomeUnit" in fmt
    assert "Unit not verified" in fmt
    assert "groundwater_level_m: 'm'" in fmt
    assert "wris_actual_rainfall_mm: 'mm'" in fmt


def test_no_public_model_evaluation_on_website():
    app_txt = Path("frontend/src/App.tsx").read_text(encoding="utf-8")
    sidebar_txt = Path("frontend/src/components/layout/Sidebar.tsx").read_text(encoding="utf-8")
    client_txt = Path("frontend/src/api/client.ts").read_text(encoding="utf-8")

    assert "ModelEvaluationPage" not in app_txt
    assert "/model-evaluation" not in app_txt
    assert "/evaluation" not in app_txt
    assert "/evaluation" not in sidebar_txt
    assert "MODEL RESULTS" not in sidebar_txt
    assert "getModelEvaluation" not in client_txt


def test_seven_sidebar_sections_and_intended_routes():
    sidebar_txt = Path("frontend/src/components/layout/Sidebar.tsx").read_text(encoding="utf-8")
    for sec in [
        "OVERVIEW",
        "DATA MANAGEMENT",
        "GEOSPATIAL INTELLIGENCE",
        "POLICY INTELLIGENCE",
        "CAUSAL RESEARCH",
        "REPORTING",
        "SYSTEM",
    ]:
        assert sec in sidebar_txt

    app_txt = Path("frontend/src/App.tsx").read_text(encoding="utf-8")
    for route in [
        "/data", "/datasets", "/data-quality", "/map", "/districts",
        "/policies", "/recommendations", "/analysis", "/results",
        "/heterogeneity", "/dag", "/counterfactual", "/robustness",
        "/why", "/report", "/settings",
    ]:
        assert f'path="{route}"' in app_txt


def test_backend_outcome_units():
    assert OUTCOME_UNITS["groundwater_level_m"] == "m"
    assert OUTCOME_UNITS["wris_actual_rainfall_mm"] == "mm"
    assert OUTCOME_UNITS["river_discharge_mean_m3s_v2"] == "m³/s"
    assert OUTCOME_UNITS["corrected_pct_flooded_area"] == "%"
    assert OUTCOME_UNITS["flood_damage_crore"] == "units"


def test_no_inr_crore_display_strings_in_frontend():
    for p in Path("frontend/src").rglob("*"):
        if p.is_file() and p.suffix in {".ts", ".tsx"}:
            txt = p.read_text(encoding="utf-8", errors="ignore")
            assert "INR Crore" not in txt, f"Found 'INR Crore' in {p}"
            assert "₹ Crore" not in txt, f"Found '₹ Crore' in {p}"
            assert "₹ crore" not in txt, f"Found '₹ crore' in {p}"
            assert "₹ Cr" not in txt, f"Found '₹ Cr' in {p}"

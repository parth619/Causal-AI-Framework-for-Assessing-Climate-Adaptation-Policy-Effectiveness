"""
Phase 5 Causal Engine Enhancement Tests:
- Readiness gating (DATA NOT READY / NOT ESTIMABLE FOR CURRENT DESIGN)
- DML clustered SE & nuisance diagnostics
- DiD event-study coefficients
- IPW Effective Sample Size (ESS) & PSM pre/post SMD
- Counterfactual DATA NOT READY gating
- Versioned artifact persistence & reproducibility
"""

import pytest
import pandas as pd
import numpy as np
from causal_engine.engine import CAFEMHCausalEngine
from causal_engine.counterfactual import CounterfactualEngine


def test_readiness_gating_on_v2_missing_outcome():
    df_v2 = pd.read_csv("data/processed/maharashtra_analytical_panel_v2.csv")
    engine = CAFEMHCausalEngine(random_state=42)
    r = engine.validate_readiness(df_v2, "policy_treatment", "flood_damage_crore")
    assert r["status"] == "DATA NOT READY"
    with pytest.raises(ValueError, match="DATA NOT READY"):
        engine.run_full_analysis(df_v2, "policy_treatment", "flood_damage_crore")


def test_readiness_gating_single_arm_treatment():
    df = pd.DataFrame({
        "district_id": [f"D{i}" for i in range(20)],
        "year": [2020] * 20,
        "policy_treatment": [1] * 20,
        "groundwater_level_m": np.linspace(2.0, 10.0, 20),
        "area_sq_km": np.linspace(100.0, 500.0, 20),
    })
    engine = CAFEMHCausalEngine(random_state=42)
    r = engine.validate_readiness(df, "policy_treatment", "groundwater_level_m")
    assert r["status"] == "NOT ESTIMABLE FOR CURRENT DESIGN"


def test_counterfactual_refuses_missing_outcome():
    df_v2 = pd.read_csv("data/processed/maharashtra_analytical_panel_v2.csv")
    cf = CounterfactualEngine(random_state=42)
    with pytest.raises(ValueError, match="DATA NOT READY"):
        cf.fit(df_v2, "policy_treatment", "flood_damage_crore", ["area_sq_km", "mean_elevation_m"])


def test_estimators_diagnostics_and_artifacts(tmp_path):
    df_v2 = pd.read_csv("data/processed/maharashtra_analytical_panel_v2.csv")
    engine = CAFEMHCausalEngine(random_state=42)
    res = engine.run_full_analysis(
        df_v2,
        treatment_col="policy_treatment",
        outcome_col="groundwater_level_m",
        adjustment_cols=["area_sq_km", "mean_elevation_m", "coastal", "corrected_pct_flooded_area"],
        estimator_choice="all",
        run_refutations=False,
    )
    all_est = res["all_estimates"]
    assert all_est["dml"].model_metadata["se_clustered_district"] is not None
    assert all_est["ipw"].model_metadata["ess_total"] > 0
    assert "smd_before" in all_est["psm"].model_metadata
    assert "smd_after" in all_est["psm"].model_metadata
    assert "parallel_trends_diagnostics" in all_est["did"].model_metadata

    run_id = engine.save_versioned_artifacts(res, dataset_version="2.0.0", is_synthetic=False, artifacts_root=tmp_path)
    assert (tmp_path / "causal_results" / f"{run_id}.json").exists()
    assert (tmp_path / "causal_diagnostics" / f"{run_id}.json").exists()
    assert (tmp_path / "metadata" / f"{run_id}.json").exists()


def test_reproducibility_with_fixed_seed():
    df_v2 = pd.read_csv("data/processed/maharashtra_analytical_panel_v2.csv")
    adj = ["area_sq_km", "mean_elevation_m", "coastal", "corrected_pct_flooded_area"]
    e1 = CAFEMHCausalEngine(random_state=42).run_full_analysis(df_v2, "policy_treatment", "groundwater_level_m", adj, estimator_choice="dml", run_refutations=False)
    e2 = CAFEMHCausalEngine(random_state=42).run_full_analysis(df_v2, "policy_treatment", "groundwater_level_m", adj, estimator_choice="dml", run_refutations=False)
    assert e1["primary_result"].estimate == e2["primary_result"].estimate
    assert e1["primary_result"].standard_error == e2["primary_result"].standard_error

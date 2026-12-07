"""
Tests for OLS, IPW, PSM, DiD, DML, and Causal Forest Estimators
"""

import pytest
import numpy as np
import pandas as pd
from causal_engine.estimators.ols import OLSEstimator
from causal_engine.estimators.propensity import PropensityEstimator
from causal_engine.estimators.did import DiDEstimator
from causal_engine.estimators.dml import DMLEstimator
from causal_engine.estimators.causal_forest import CausalForestEstimator

@pytest.fixture
def panel_data():
    rng = np.random.RandomState(42)
    rows = []
    for d in range(10):
        for yr in range(2015, 2021):
            x1 = rng.normal(100, 15)
            x2 = rng.uniform(10, 50)
            is_treated = 1 if (d >= 5 and yr >= 2018) else 0
            # True treatment effect = -15.0
            y = 100 + 0.8 * x1 - 0.5 * x2 - 15.0 * is_treated + rng.normal(0, 3)
            rows.append({
                "district_id": f"MH_D{d}",
                "district_name": f"District {d}",
                "year": yr,
                "policy_treatment": is_treated,
                "flood_damage": y,
                "x1": x1,
                "x2": x2
            })
    return pd.DataFrame(rows)

def test_ols_estimator(panel_data):
    ols = OLSEstimator()
    res = ols.fit(panel_data, "policy_treatment", "flood_damage", ["x1", "x2"], include_district_fe=False)
    assert res.estimate < -5.0
    assert res.sample_size == len(panel_data)

def test_ipw_estimator(panel_data):
    prop = PropensityEstimator()
    res = prop.fit_ipw(panel_data, "policy_treatment", "flood_damage", ["x1", "x2"])
    assert res.estimate < -5.0
    assert res.overlap_diagnostics is not None

def test_did_estimator(panel_data):
    did = DiDEstimator()
    res = did.fit(panel_data, "policy_treatment", "flood_damage", ["x1", "x2"], intervention_year=2018)
    assert res.estimate < -5.0
    assert "parallel_trends_diagnostics" in res.model_metadata

def test_dml_estimator(panel_data):
    dml = DMLEstimator(n_folds=3, n_estimators=40, random_state=42)
    res = dml.fit(panel_data, "policy_treatment", "flood_damage", ["x1", "x2"])
    # Estimate should be close to true parameter -15.0
    assert -25.0 <= res.estimate <= -5.0
    assert res.standard_error > 0

def test_causal_forest_estimator(panel_data):
    cf = CausalForestEstimator(n_estimators=50, max_depth=4, random_state=42)
    res = cf.fit(panel_data, "policy_treatment", "flood_damage", ["x1", "x2"])
    assert len(res.heterogeneous_effects) > 0
    assert res.estimate < -5.0

"""
Tests for Counterfactual Simulation Engine
"""

import pytest
import numpy as np
import pandas as pd
from causal_engine.counterfactual import CounterfactualEngine

@pytest.fixture
def test_df():
    rng = np.random.RandomState(42)
    n = 150
    x = rng.uniform(50, 150, n)
    t = rng.binomial(1, 0.5, n)
    y = 50 + 0.5 * x - 20 * t + rng.normal(0, 2, n)
    return pd.DataFrame({"policy_treatment": t, "flood_damage": y, "x": x})

def test_counterfactual_simulation(test_df):
    engine = CounterfactualEngine()
    engine.fit(test_df, "policy_treatment", "flood_damage", ["x"])
    
    res = engine.simulate(
        district_id="MH_TEST",
        district_name="Test District",
        target_year=2024,
        policy_name="Test Policy",
        covariates={"x": 100.0},
        actual_treatment=1,
        simulated_treatment=0,
        observed_outcome=80.0
    )
    
    assert res.district_id == "MH_TEST"
    assert res.in_support_region is True
    # Without policy damage should be higher than with policy damage on identical covariates
    assert res.outcome_without_policy > res.outcome_with_policy
    # Absolute difference is with_policy - without_policy (negative = policy reduces flood damage)
    assert res.absolute_difference < 0
    assert res.percentage_change < 0

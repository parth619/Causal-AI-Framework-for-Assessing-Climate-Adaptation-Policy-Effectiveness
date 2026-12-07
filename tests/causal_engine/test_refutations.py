"""
Tests for Refutation and Sensitivity Test Battery
"""

import pytest
import numpy as np
import pandas as pd
from causal_engine.refutation.battery import RefutationBattery

@pytest.fixture
def robust_df():
    rng = np.random.RandomState(42)
    n = 150
    x = rng.normal(0, 1, n)
    t = (x + rng.normal(0, 0.5, n) > 0).astype(int)
    y = 50 + 2 * x - 18 * t + rng.normal(0, 1, n)
    return pd.DataFrame({"policy_treatment": t, "flood_damage": y, "x": x})

def test_placebo_treatment_refutation(robust_df):
    battery = RefutationBattery()
    res = battery.run_placebo_treatment_test(
        robust_df, "policy_treatment", "flood_damage", ["x"], original_effect=-18.0, n_simulations=4
    )
    assert res.test_type == "placebo_treatment"
    assert res.passed is True
    assert abs(res.refuted_effect) < 5.0

def test_e_value_calculation():
    battery = RefutationBattery()
    res = battery.calculate_e_value(original_effect=-18.0, ci_lower=-22.0, ci_upper=-14.0)
    assert res.e_value is not None
    assert res.e_value >= 1.5
    assert res.status in ["PASS", "WARNING"]

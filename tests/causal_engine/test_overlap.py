"""
Tests for Propensity Score Overlap and Common Support Diagnostics
"""

import pytest
import numpy as np
import pandas as pd
from causal_engine.overlap import OverlapAnalyzer

@pytest.fixture
def sample_data():
    rng = np.random.RandomState(42)
    n = 200
    x1 = rng.normal(0, 1, n)
    x2 = rng.normal(10, 2, n)
    prob_t = 1 / (1 + np.exp(-(0.5 * x1 + 0.1 * x2 - 1)))
    t = rng.binomial(1, prob_t)
    y = 20 + 5 * t + 2 * x1 - 0.5 * x2 + rng.normal(0, 1, n)
    return pd.DataFrame({"t": t, "y": y, "x1": x1, "x2": x2})

def test_overlap_diagnostics(sample_data):
    analyzer = OverlapAnalyzer()
    diag, ps, in_supp = analyzer.diagnose_overlap(sample_data, "t", ["x1", "x2"])
    
    assert len(ps) == len(sample_data)
    assert diag.has_sufficient_overlap is True
    assert diag.common_support_min >= 0.0
    assert diag.common_support_max <= 1.0
    assert diag.treated_count > 0
    assert diag.control_count > 0
    assert diag.max_smd_before >= 0.0

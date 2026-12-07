"""
Tests for Pearlian DAG and Causal Backdoor Identification in CAFE-MH
"""

import pytest
from causal_engine.dag import CausalGraph, build_default_maharashtra_dag

def test_dag_initialization():
    dag = build_default_maharashtra_dag()
    assert dag.treatment == "policy_treatment"
    assert dag.outcome == "flood_damage"
    assert len(dag.nodes) >= 10
    assert len(dag.edges) >= 10

def test_backdoor_adjustment_set():
    graph = CausalGraph()
    adj_set = graph.get_backdoor_adjustment_set()
    
    # Must include core confounders
    assert "monsoon_rainfall_mm" in adj_set
    assert "historical_flood_risk" in adj_set
    assert "population_density" in adj_set
    assert "mean_elevation_m" in adj_set
    
    # Must NOT include mediators or colliders
    assert "adaptation_infrastructure" not in adj_set
    assert "disaster_relief_allocation" not in adj_set

def test_dot_export():
    graph = CausalGraph()
    dot = graph.to_dot()
    assert "digraph CausalModel" in dot
    assert '"policy_treatment"' in dot
    assert '"flood_damage"' in dot

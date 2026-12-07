"""
CAFE-MH Causal Engine Package
"""

from causal_engine.engine import CAFEMHCausalEngine
from causal_engine.dag import CausalGraph, build_default_maharashtra_dag
from causal_engine.overlap import OverlapAnalyzer
from causal_engine.counterfactual import CounterfactualEngine
from causal_engine.policy_insights import PolicyRecommendationEngine
from causal_engine.schemas import (
    DAGDefinition,
    VariableRole,
    CausalEstimateResult,
    OverlapDiagnostics,
    RefutationResult,
    CATEObservation,
    CounterfactualSimulationResult,
    PolicyRecommendation
)

__all__ = [
    "CAFEMHCausalEngine",
    "CausalGraph",
    "build_default_maharashtra_dag",
    "OverlapAnalyzer",
    "CounterfactualEngine",
    "PolicyRecommendationEngine",
    "DAGDefinition",
    "VariableRole",
    "CausalEstimateResult",
    "OverlapDiagnostics",
    "RefutationResult",
    "CATEObservation",
    "CounterfactualSimulationResult",
    "PolicyRecommendation"
]

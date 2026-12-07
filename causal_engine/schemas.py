"""
CAFE-MH Causal Engine Result Schemas and Type Definitions
"""

from typing import Dict, List, Optional, Any, Union
from pydantic import BaseModel, Field
import numpy as np

class VariableRole(BaseModel):
    name: str
    role: str  # "treatment", "outcome", "confounder", "mediator", "collider", "effect_modifier", "instrument"
    description: str
    data_type: str = "numeric"
    unit: Optional[str] = None

class DAGDefinition(BaseModel):
    nodes: List[VariableRole]
    edges: List[List[str]]  # [ ["source", "target"], ... ]
    treatment: str
    outcome: str
    confounders: List[str] = Field(default_factory=list)
    mediators: List[str] = Field(default_factory=list)
    colliders: List[str] = Field(default_factory=list)
    effect_modifiers: List[str] = Field(default_factory=list)
    unobserved_confounders: List[str] = Field(default_factory=list)

class OverlapDiagnostics(BaseModel):
    has_sufficient_overlap: bool
    treated_min_ps: float
    treated_max_ps: float
    control_min_ps: float
    control_max_ps: float
    common_support_min: float
    common_support_max: float
    violations_count: int
    treated_count: int
    control_count: int
    max_smd_before: float
    max_smd_after: Optional[float] = None
    balance_status: str  # "EXCELLENT", "ACCEPTABLE", "POOR", "UNACCEPTABLE"
    warning_message: Optional[str] = None
    propensity_histogram: Optional[Dict[str, Any]] = None

class RefutationResult(BaseModel):
    test_name: str
    test_type: str  # "placebo_treatment", "random_common_cause", "data_subset", "unobserved_confounding_e_value"
    passed: bool
    status: str  # "PASS", "WARNING", "FAIL"
    original_effect: float
    refuted_effect: Optional[float] = None
    p_value: Optional[float] = None
    e_value: Optional[float] = None
    interpretation: str
    details: Dict[str, Any] = Field(default_factory=dict)

class CATEObservation(BaseModel):
    district_id: str
    district_name: str
    year: Optional[int] = None
    cate_estimate: Optional[float] = None
    ci_lower: Optional[float] = None
    ci_upper: Optional[float] = None
    standard_error: Optional[float] = None
    treatment_status: int = 0
    observed_outcome: Optional[float] = None
    counterfactual_outcome: Optional[float] = None
    key_drivers: Dict[str, float] = Field(default_factory=dict)

class CausalEstimateResult(BaseModel):
    estimator_name: str  # "OLS_Baseline", "IPW", "PSM", "DiD_TWFE", "DML", "CausalForest"
    treatment_variable: str
    outcome_variable: str
    estimate: Optional[float] = None
    standard_error: Optional[float] = None
    ci_lower: Optional[float] = None
    ci_upper: Optional[float] = None
    p_value: Optional[float] = None
    t_stat: Optional[float] = None
    sample_size: int
    treated_units: int = 0
    control_units: int = 0
    adjustment_set: List[str] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
    overlap_diagnostics: Optional[OverlapDiagnostics] = None
    refutation_results: List[RefutationResult] = Field(default_factory=list)
    heterogeneous_effects: List[CATEObservation] = Field(default_factory=list)
    model_metadata: Dict[str, Any] = Field(default_factory=dict)
    summary_text: str

class CounterfactualSimulationResult(BaseModel):
    district_id: str
    district_name: str
    target_year: int
    policy_name: str
    actual_treatment: int
    simulated_treatment: int
    observed_outcome: float
    counterfactual_outcome: float
    outcome_with_policy: float = 0.0
    outcome_without_policy: float = 0.0
    absolute_difference: float = 0.0
    effect_difference: float = 0.0
    percentage_change: float = 0.0
    uncertainty_ci_lower: float
    uncertainty_ci_upper: float
    in_support_region: bool
    support_warning: Optional[str] = None
    method_used: str
    covariates_snapshot: Dict[str, float] = Field(default_factory=dict)

class PolicyRecommendation(BaseModel):
    recommendation_id: str
    policy_name: str
    action_type: str  # "SUPPORT", "CAUTION", "FURTHER_EVALUATION", "TARGETED_MODIFICATION"
    priority_level: str  # "HIGH", "MEDIUM", "LOW", "RESEARCH_PRIORITY"
    headline: str
    evidence_summary: str
    causal_effect_magnitude: str
    statistical_robustness: str
    top_beneficiary_districts: List[str]
    districts_with_uncertain_effects: List[str]
    policy_caveats: List[str]
    sdg_alignment: str = "SDG 13 - Climate Action (Target 13.1)"

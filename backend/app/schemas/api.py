"""
CAFE-MH FastAPI Pydantic V2 Schemas for Requests and Responses
"""

from typing import Dict, List, Optional, Any, Union
from pydantic import BaseModel, Field, EmailStr, field_validator
from datetime import datetime

# --- Auth & User Schemas ---
class TokenSchema(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    email: str
    full_name: str
    role: str

class LoginRequest(BaseModel):
    email: str
    password: str

class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str
    role: str = "researcher"

class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    is_active: bool
    created_at: Optional[datetime] = None

# --- District Schemas ---
class DistrictResponse(BaseModel):
    id: int
    district_id: str
    district_name: str
    division: str
    area_sq_km: float
    mean_elevation_m: float
    coastal: bool
    coastal_distance_km: float
    river_basin: Optional[str] = None
    historical_flood_risk: str
    center_lat: float
    center_lon: float
    baseline_rainfall_mm: float

# --- Dataset Schemas ---
class DatasetResponse(BaseModel):
    id: int
    dataset_id: str
    dataset_name: str
    category: str
    publisher: str
    official_source: str
    source_url: str
    license: str
    temporal_coverage: str
    geographic_coverage: str
    resolution: str
    file_format: str
    row_count: int
    is_synthetic: bool
    synthetic_label: Optional[str] = None
    description: Optional[str] = None
    created_at: Optional[datetime] = None

class DataQualityResponse(BaseModel):
    total_rows: int
    total_districts: int
    district_list: List[str]
    year_range: List[int]
    is_balanced_panel: bool
    missingness_by_column: Dict[str, float]
    max_missing_pct: float
    duplicate_records_count: int
    outlier_flags: Dict[str, int]
    treatment_distribution: Dict[str, int]
    treatment_prevalence_pct: float
    treated_districts_count: int
    untreated_districts_count: int
    is_suitable_for_causal_analysis: bool
    data_quality_score: float
    quality_grade: str
    warnings: List[str]
    dataset_metadata: Dict[str, Any]

# --- Policy Schemas ---
VALID_LIFECYCLE_STATUSES = {
    "Proposed", "Announced", "Approved", "Implemented", "Completed", "Discontinued", "Unknown / Unverified"
}
VALID_VERIFICATION_STATUSES = {"Verified", "Partially Verified", "Unverified"}

class PolicyCreate(BaseModel):
    policy_code: Optional[str] = None
    policy_name: str
    policy_type: str
    lead_agency: str
    government_department: Optional[str] = None
    description: Optional[str] = None
    objectives: Optional[str] = None
    intervention_type: Optional[str] = None
    total_budget_crores: float = 0.0
    approved_budget_crore: Optional[float] = None
    allocated_budget_crore: Optional[float] = None
    released_funds_crore: Optional[float] = None
    actual_expenditure_crore: Optional[float] = None
    budget_currency: str = "INR"
    budget_financial_year: Optional[str] = None
    budget_source: Optional[str] = None
    funding_source: Optional[str] = None
    start_year: int
    announcement_date: Optional[str] = None
    approval_date: Optional[str] = None
    implementation_date: Optional[str] = None
    completion_date: Optional[str] = None
    duration_years: Optional[int] = None
    lifecycle_status: str = "Unknown / Unverified"
    geographic_coverage: Optional[str] = "Unknown"
    district_coverage: List[str] = Field(default_factory=list)
    river_basin: Optional[str] = None
    source_url: Optional[str] = None
    supporting_document: Optional[str] = None
    evidence_category: Optional[str] = "Unverified source"
    verification_status: str = "Unverified"
    last_verified_date: Optional[str] = None
    data_provenance: Optional[str] = None
    research_notes: Optional[str] = None
    is_preventive: bool = True

class PolicyUpdate(BaseModel):
    government_department: Optional[str] = None
    description: Optional[str] = None
    objectives: Optional[str] = None
    intervention_type: Optional[str] = None
    approved_budget_crore: Optional[float] = None
    allocated_budget_crore: Optional[float] = None
    released_funds_crore: Optional[float] = None
    actual_expenditure_crore: Optional[float] = None
    funding_source: Optional[str] = None
    announcement_date: Optional[str] = None
    approval_date: Optional[str] = None
    implementation_date: Optional[str] = None
    completion_date: Optional[str] = None
    lifecycle_status: Optional[str] = None
    geographic_coverage: Optional[str] = None
    district_coverage: Optional[List[str]] = None
    source_url: Optional[str] = None
    supporting_document: Optional[str] = None
    evidence_category: Optional[str] = None
    verification_status: Optional[str] = None
    last_verified_date: Optional[str] = None
    research_notes: Optional[str] = None
    is_preventive: Optional[bool] = None

class PolicyResponse(BaseModel):
    id: int
    policy_code: Optional[str] = None
    policy_name: str
    policy_type: str
    lead_agency: str
    government_department: Optional[str] = None
    description: Optional[str] = None
    objectives: Optional[str] = None
    intervention_type: Optional[str] = None
    total_budget_crores: float
    approved_budget_crore: Optional[float] = None
    allocated_budget_crore: Optional[float] = None
    released_funds_crore: Optional[float] = None
    actual_expenditure_crore: Optional[float] = None
    budget_currency: Optional[str] = "INR"
    budget_financial_year: Optional[str] = None
    budget_source: Optional[str] = None
    funding_source: Optional[str] = None
    start_year: int
    announcement_date: Optional[str] = None
    approval_date: Optional[str] = None
    implementation_date: Optional[str] = None
    completion_date: Optional[str] = None
    duration_years: Optional[int] = None
    lifecycle_status: str = "Unknown / Unverified"
    geographic_coverage: Optional[str] = "Unknown"
    district_coverage: List[str] = Field(default_factory=list)
    river_basin: Optional[str] = None
    source_url: Optional[str] = None
    supporting_document: Optional[str] = None
    evidence_category: Optional[str] = None
    verification_status: str = "Unverified"
    last_verified_date: Optional[str] = None
    data_provenance: Optional[str] = None
    research_notes: Optional[str] = None
    is_preventive: bool = True
    is_active: bool
    created_at: Optional[datetime] = None

    @field_validator("district_coverage", mode="before")
    @classmethod
    def coerce_none_list(cls, v):
        return [] if v is None else v

    model_config = {"from_attributes": True}

# --- Analysis & Causal Schemas ---
class AnalysisRunRequest(BaseModel):
    dataset_id: Optional[int] = None
    dataset_name: Optional[str] = None
    treatment_variable: str = "irrigation_infrastructure_high"
    outcome_variable: str = "max_24h_rainfall_mm"
    adjustment_set: Optional[List[str]] = None
    estimator: str = "all"  # "all", "dml", "causal_forest", "ipw", "did", "ols"
    run_refutations: bool = True
    is_demo_mode: bool = False

class TreatmentEffectResponse(BaseModel):
    estimator_name: str
    estimate: Optional[float] = None
    standard_error: Optional[float] = None
    ci_lower: Optional[float] = None
    ci_upper: Optional[float] = None
    p_value: Optional[float] = None
    t_stat: Optional[float] = None
    sample_size: int
    status: str = "ESTIMABLE"
    summary_text: Optional[str] = None

class CATEResponse(BaseModel):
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

class RefutationResponse(BaseModel):
    test_name: str
    test_type: str
    passed: bool
    status: str
    original_effect: float
    refuted_effect: Optional[float] = None
    p_value: Optional[float] = None
    e_value: Optional[float] = None
    interpretation: str
    details: Dict[str, Any] = Field(default_factory=dict)

class PolicyRecommendationResponse(BaseModel):
    recommendation_id: str
    policy_name: str
    action_type: str
    priority_level: str
    headline: str
    evidence_summary: str
    causal_effect_magnitude: str
    statistical_robustness: str
    top_beneficiary_districts: List[str]
    districts_with_uncertain_effects: List[str]
    policy_caveats: List[str]
    sdg_alignment: str

class AnalysisDetailResponse(BaseModel):
    id: int
    run_id: str
    dataset_id: int
    treatment_variable: str
    outcome_variable: str
    estimator_chosen: str
    status: str
    estimate_value: Optional[float] = None
    standard_error: Optional[float] = None
    ci_lower: Optional[float] = None
    ci_upper: Optional[float] = None
    p_value: Optional[float] = None
    sample_size: Optional[int] = None
    is_synthetic: bool
    summary_text: Optional[str] = None
    adjustment_set: List[str] = Field(default_factory=list)
    overlap_diagnostics: Dict[str, Any] = Field(default_factory=dict)
    model_metadata: Dict[str, Any] = Field(default_factory=dict)
    treatment_effects: List[TreatmentEffectResponse] = Field(default_factory=list)
    heterogeneous_effects: List[CATEResponse] = Field(default_factory=list)
    robustness_tests: List[RefutationResponse] = Field(default_factory=list)
    recommendations: List[PolicyRecommendationResponse] = Field(default_factory=list)
    created_at: Optional[datetime] = None

# --- Counterfactual Simulator Schemas ---
class CounterfactualRequest(BaseModel):
    analysis_run_id: Optional[int] = None
    district_id: str
    target_year: int = 2024
    simulated_treatment: int  # 0 or 1
    custom_rainfall_anomaly_pct: Optional[float] = None
    custom_extreme_events: Optional[int] = None
    treatment_variable: Optional[str] = None
    outcome_variable: Optional[str] = None
    dataset_id: Optional[int] = None
    is_demo_mode: Optional[bool] = False

class CounterfactualResponse(BaseModel):
    district_id: str
    district_name: str
    target_year: int
    policy_name: str
    actual_treatment: int
    simulated_treatment: int
    treatment_variable: str = "policy_treatment"
    outcome_variable: str = "flood_damage_crore"
    outcome_unit: str = "units"
    dataset_name: str = "Maharashtra Flood & Policy Master Panel"
    causal_model: str = "T-Learner Dual Response Surfaces (Random Forest Regression)"
    analysis_period: str = "2006–2025 (20 Years)"
    actual_policy_active: bool = False
    adjustment_variables: List[str] = Field(default_factory=list)
    observed_outcome: float
    counterfactual_outcome: float
    outcome_with_policy: float = 0.0
    outcome_without_policy: float = 0.0
    absolute_difference: float = 0.0
    effect_difference: float = 0.0
    percentage_change: Optional[float] = 0.0
    uncertainty_ci_lower: float
    uncertainty_ci_upper: float
    in_support_region: bool
    support_warning: Optional[str] = None
    method_used: str
    covariates_snapshot: Dict[str, float] = Field(default_factory=dict)
    comparability_note: Optional[str] = None
    dml_ate: Optional[float] = None
    dml_se: Optional[float] = None
    dml_ci_lower: Optional[float] = None
    dml_ci_upper: Optional[float] = None
    dml_p_value: Optional[float] = None
    dml_model_name: Optional[str] = None

# --- Report Generation Schemas ---
class ReportGenerateRequest(BaseModel):
    analysis_run_id: int
    format: str = "markdown"  # "markdown", "html", "json"
    include_raw_data_summary: bool = True
    include_did_checks: bool = True
    include_refutations: bool = True

class ReportResponse(BaseModel):
    report_id: str
    title: str
    format: str
    content: str
    generated_at: str

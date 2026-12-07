"""
CAFE-MH Relational Database Models (SQLAlchemy ORM)
Strictly normalized schemas for districts, datasets, policies, causal runs, CATE, counterfactuals, and audit trails.
"""

from sqlalchemy import (
    Column, Integer, String, Float, Boolean, Text, JSON, DateTime, ForeignKey, Index
)
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from backend.app.models.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), default="researcher", nullable=False)  # "admin", "researcher", "policy_analyst"
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    analysis_runs = relationship("AnalysisRun", back_populates="user")
    audit_logs = relationship("AuditLog", back_populates="user")

class District(Base):
    __tablename__ = "districts"
    
    id = Column(Integer, primary_key=True, index=True)
    district_id = Column(String(20), unique=True, index=True, nullable=False)  # e.g. "MH_KOL"
    district_name = Column(String(100), unique=True, index=True, nullable=False)  # e.g. "Kolhapur"
    division = Column(String(50), index=True, nullable=False)  # "Konkan", "Pune", "Nashik", etc.
    lgd_code = Column(Integer, nullable=True)
    census_code_2011 = Column(String(20), nullable=True)
    area_sq_km = Column(Float, nullable=False)
    mean_elevation_m = Column(Float, nullable=False)
    coastal = Column(Boolean, default=False, nullable=False)
    coastal_distance_km = Column(Float, default=0.0)
    river_basin = Column(String(150), nullable=True)
    historical_flood_risk = Column(String(50), default="Moderate")
    center_lat = Column(Float, nullable=False)
    center_lon = Column(Float, nullable=False)
    baseline_rainfall_mm = Column(Float, nullable=False)
    
    policy_implementations = relationship("PolicyImplementation", back_populates="district")

class Dataset(Base):
    __tablename__ = "datasets"
    
    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(String(100), unique=True, index=True, nullable=False)
    dataset_name = Column(String(255), nullable=False)
    category = Column(String(50), index=True, nullable=False)  # "CLIMATE", "DISASTER_OUTCOME", "POLICY_TREATMENT", "MASTER_PANEL"
    publisher = Column(String(255), nullable=False)
    official_source = Column(String(255), nullable=False)
    source_url = Column(Text, nullable=False)
    license = Column(String(100), nullable=False)
    temporal_coverage = Column(String(100), nullable=False)
    geographic_coverage = Column(String(100), default="Maharashtra, India (36 Districts)")
    resolution = Column(String(50), default="District-Year")
    file_format = Column(String(20), default="CSV")
    file_path = Column(String(500), nullable=False)
    file_hash_sha256 = Column(String(64), nullable=True)
    row_count = Column(Integer, default=0)
    is_synthetic = Column(Boolean, default=False, nullable=False)
    synthetic_label = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    analysis_runs = relationship("AnalysisRun", back_populates="dataset")

class Policy(Base):
    __tablename__ = "policies"
    
    id = Column(Integer, primary_key=True, index=True)
    policy_code = Column(String(64), unique=True, index=True, nullable=True)
    policy_name = Column(String(255), unique=True, index=True, nullable=False)
    policy_type = Column(String(255), nullable=False)
    lead_agency = Column(String(255), nullable=False)
    government_department = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    objectives = Column(Text, nullable=True)
    intervention_type = Column(String(255), nullable=True, index=True)
    total_budget_crores = Column(Float, default=0.0)
    approved_budget_crore = Column(Float, nullable=True)
    allocated_budget_crore = Column(Float, nullable=True)
    released_funds_crore = Column(Float, nullable=True)
    actual_expenditure_crore = Column(Float, nullable=True)
    budget_currency = Column(String(16), default="INR", nullable=True)
    budget_financial_year = Column(String(32), nullable=True)
    budget_source = Column(String(255), nullable=True)
    funding_source = Column(String(255), nullable=True)
    start_year = Column(Integer, nullable=False)
    announcement_date = Column(String(32), nullable=True)
    approval_date = Column(String(32), nullable=True)
    implementation_date = Column(String(32), nullable=True)
    completion_date = Column(String(32), nullable=True)
    duration_years = Column(Integer, nullable=True)
    lifecycle_status = Column(String(40), default="Unknown / Unverified", nullable=False, index=True)
    geographic_coverage = Column(Text, default="Unknown", nullable=True)
    district_coverage = Column(JSON, default=list)
    river_basin = Column(String(255), nullable=True)
    source_url = Column(Text, nullable=True)
    supporting_document = Column(Text, nullable=True)
    evidence_category = Column(String(100), default="Unverified source", nullable=True)
    verification_status = Column(String(50), default="Unverified", nullable=False, index=True)
    last_verified_date = Column(String(32), nullable=True)
    data_provenance = Column(String(255), nullable=True)
    research_notes = Column(Text, nullable=True)
    is_preventive = Column(Boolean, default=True, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    implementations = relationship("PolicyImplementation", back_populates="policy")
    analysis_runs = relationship("AnalysisRun", back_populates="policy")

class PolicyImplementation(Base):
    __tablename__ = "policy_implementations"
    
    id = Column(Integer, primary_key=True, index=True)
    policy_id = Column(Integer, ForeignKey("policies.id"), nullable=False)
    district_id = Column(String(20), ForeignKey("districts.district_id"), nullable=False)
    implementation_year = Column(Integer, nullable=False)
    status = Column(String(50), default="Active")
    budget_allocated_crores = Column(Float, default=0.0)
    
    policy = relationship("Policy", back_populates="implementations")
    district = relationship("District", back_populates="policy_implementations")

class AnalysisRun(Base):
    __tablename__ = "analysis_runs"
    
    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(String(64), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False)
    policy_id = Column(Integer, ForeignKey("policies.id"), nullable=True)
    
    treatment_variable = Column(String(100), nullable=False)
    outcome_variable = Column(String(100), nullable=False)
    adjustment_set = Column(JSON, default=list)
    estimator_chosen = Column(String(50), default="DML", nullable=False)
    status = Column(String(30), default="COMPLETED", nullable=False)  # "QUEUED", "RUNNING", "COMPLETED", "FAILED"
    
    # Primary estimate summary
    estimate_value = Column(Float, nullable=True)
    standard_error = Column(Float, nullable=True)
    ci_lower = Column(Float, nullable=True)
    ci_upper = Column(Float, nullable=True)
    p_value = Column(Float, nullable=True)
    sample_size = Column(Integer, nullable=True)
    
    is_synthetic = Column(Boolean, default=False)
    summary_text = Column(Text, nullable=True)
    model_metadata = Column(JSON, default=dict)
    overlap_diagnostics = Column(JSON, default=dict)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    user = relationship("User", back_populates="analysis_runs")
    dataset = relationship("Dataset", back_populates="analysis_runs")
    policy = relationship("Policy", back_populates="analysis_runs")
    treatment_effects = relationship("TreatmentEffect", back_populates="analysis_run", cascade="all, delete-orphan")
    heterogeneous_effects = relationship("HeterogeneousEffect", back_populates="analysis_run", cascade="all, delete-orphan")
    counterfactuals = relationship("CounterfactualRecord", back_populates="analysis_run", cascade="all, delete-orphan")
    robustness_tests = relationship("RobustnessRecord", back_populates="analysis_run", cascade="all, delete-orphan")
    recommendations = relationship("PolicyRecommendationRecord", back_populates="analysis_run", cascade="all, delete-orphan")

class TreatmentEffect(Base):
    __tablename__ = "treatment_effects"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_run_id = Column(Integer, ForeignKey("analysis_runs.id"), nullable=False)
    estimator_name = Column(String(50), nullable=False)
    estimate = Column(Float, nullable=True)
    standard_error = Column(Float, nullable=True)
    ci_lower = Column(Float, nullable=True)
    ci_upper = Column(Float, nullable=True)
    p_value = Column(Float, nullable=True)
    t_stat = Column(Float, nullable=True)
    sample_size = Column(Integer, nullable=False, default=0)
    status = Column(String(50), default="ESTIMABLE")
    summary_text = Column(Text, nullable=True)
    
    analysis_run = relationship("AnalysisRun", back_populates="treatment_effects")

class HeterogeneousEffect(Base):
    __tablename__ = "heterogeneous_effects"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_run_id = Column(Integer, ForeignKey("analysis_runs.id"), nullable=False)
    district_id = Column(String(20), nullable=False, index=True)
    district_name = Column(String(100), nullable=False)
    cate_estimate = Column(Float, nullable=True)
    ci_lower = Column(Float, nullable=True)
    ci_upper = Column(Float, nullable=True)
    standard_error = Column(Float, nullable=True)
    treatment_status = Column(Integer, default=0)
    observed_outcome = Column(Float, nullable=True)
    counterfactual_outcome = Column(Float, nullable=True)
    key_drivers = Column(JSON, default=dict)
    
    analysis_run = relationship("AnalysisRun", back_populates="heterogeneous_effects")

class CounterfactualRecord(Base):
    __tablename__ = "counterfactual_records"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_run_id = Column(Integer, ForeignKey("analysis_runs.id"), nullable=False)
    district_id = Column(String(20), nullable=False, index=True)
    district_name = Column(String(100), nullable=False)
    target_year = Column(Integer, nullable=False)
    actual_treatment = Column(Integer, nullable=False)
    simulated_treatment = Column(Integer, nullable=False)
    observed_outcome = Column(Float, nullable=False)
    counterfactual_outcome = Column(Float, nullable=False)
    effect_difference = Column(Float, nullable=False)
    percentage_change = Column(Float, nullable=False)
    uncertainty_ci_lower = Column(Float, nullable=False)
    uncertainty_ci_upper = Column(Float, nullable=False)
    in_support_region = Column(Boolean, default=True)
    support_warning = Column(Text, nullable=True)
    
    analysis_run = relationship("AnalysisRun", back_populates="counterfactuals")

class RobustnessRecord(Base):
    __tablename__ = "robustness_records"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_run_id = Column(Integer, ForeignKey("analysis_runs.id"), nullable=False)
    test_name = Column(String(100), nullable=False)
    test_type = Column(String(50), nullable=False)
    passed = Column(Boolean, nullable=False)
    status = Column(String(20), nullable=False)
    original_effect = Column(Float, nullable=False)
    refuted_effect = Column(Float, nullable=True)
    p_value = Column(Float, nullable=True)
    e_value = Column(Float, nullable=True)
    interpretation = Column(Text, nullable=False)
    
    analysis_run = relationship("AnalysisRun", back_populates="robustness_tests")

class PolicyRecommendationRecord(Base):
    __tablename__ = "policy_recommendations"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_run_id = Column(Integer, ForeignKey("analysis_runs.id"), nullable=False)
    policy_name = Column(String(255), nullable=False)
    action_type = Column(String(50), nullable=False)
    priority_level = Column(String(30), nullable=False)
    headline = Column(String(255), nullable=False)
    evidence_summary = Column(Text, nullable=False)
    causal_effect_magnitude = Column(String(100), nullable=False)
    statistical_robustness = Column(String(100), nullable=False)
    top_beneficiary_districts = Column(JSON, default=list)
    districts_with_uncertain_effects = Column(JSON, default=list)
    policy_caveats = Column(JSON, default=list)
    sdg_alignment = Column(String(255), default="SDG 13 - Climate Action (Target 13.1)")
    
    analysis_run = relationship("AnalysisRun", back_populates="recommendations")

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False, index=True)
    resource_type = Column(String(50), nullable=False)
    resource_id = Column(String(100), nullable=True)
    details_json = Column(JSON, default=dict)
    ip_address = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    user = relationship("User", back_populates="audit_logs")

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
  created_at?: string;
}

export interface District {
  id: number;
  district_id: string;
  district_name: string;
  division: string;
  area_sq_km: number;
  mean_elevation_m: number;
  coastal: boolean;
  coastal_distance_km: number;
  river_basin?: string;
  historical_flood_risk: string;
  center_lat: number;
  center_lon: number;
  baseline_rainfall_mm: number;
}

export interface Dataset {
  id: number;
  dataset_id: string;
  dataset_name: string;
  category: string;
  publisher: string;
  official_source: string;
  source_url: string;
  license: string;
  temporal_coverage: string;
  geographic_coverage: string;
  resolution: string;
  file_format: string;
  file_path?: string;
  row_count: number;
  is_synthetic: boolean;
  synthetic_label?: string;
  description?: string;
  created_at?: string;
}

export interface DataQualityReport {
  total_rows: number;
  total_districts: number;
  district_list: string[];
  year_range: number[];
  is_balanced_panel: boolean;
  missingness_by_column: Record<string, number>;
  max_missing_pct: number;
  duplicate_records_count: number;
  outlier_flags: Record<string, number>;
  treatment_distribution: Record<string, number>;
  treatment_prevalence_pct: number;
  treated_districts_count: number;
  untreated_districts_count: number;
  is_suitable_for_causal_analysis: boolean;
  data_quality_score: number;
  quality_grade: string;
  warnings: string[];
  dataset_metadata: Record<string, any>;
}

export interface Policy {
  id: number;
  policy_code?: string;
  policy_name: string;
  policy_type: string;
  lead_agency: string;
  government_department?: string;
  description?: string;
  objectives?: string;
  intervention_type?: string;
  total_budget_crores: number;
  approved_budget_crore?: number | null;
  allocated_budget_crore?: number | null;
  released_funds_crore?: number | null;
  actual_expenditure_crore?: number | null;
  budget_currency?: string;
  budget_financial_year?: string;
  budget_source?: string;
  funding_source?: string;
  start_year: number;
  announcement_date?: string;
  approval_date?: string;
  implementation_date?: string;
  completion_date?: string;
  duration_years?: number;
  lifecycle_status: string;
  geographic_coverage?: string;
  district_coverage: string[];
  river_basin?: string;
  source_url?: string;
  supporting_document?: string;
  evidence_category?: string;
  verification_status: string;
  last_verified_date?: string;
  data_provenance?: string;
  research_notes?: string;
  is_preventive: boolean;
  is_active: boolean;
}

export interface VariableRole {
  name: string;
  role: string;
  description: string;
  data_type: string;
  unit?: string;
}

export interface DAGInfo {
  treatment: string;
  outcome: string;
  nodes: VariableRole[];
  edges: string[][];
  confounders: string[];
  mediators: string[];
  colliders: string[];
  effect_modifiers: string[];
  adjustment_set: string[];
  dot: string;
}

export interface TreatmentEffect {
  estimator_name: string;
  estimate: number;
  standard_error: number;
  ci_lower: number;
  ci_upper: number;
  p_value: number;
  t_stat?: number;
  sample_size: number;
  summary_text?: string;
}

export interface CATEObservation {
  district_id: string;
  district_name: string;
  year?: number;
  cate_estimate: number;
  ci_lower: number;
  ci_upper: number;
  standard_error: number;
  treatment_status: number;
  observed_outcome: number;
  counterfactual_outcome: number;
  key_drivers: Record<string, number>;
}

export interface RefutationTest {
  test_name: string;
  test_type: string;
  passed: boolean;
  status: 'PASS' | 'WARNING' | 'FAIL';
  original_effect: number;
  refuted_effect?: number;
  p_value?: number;
  e_value?: number;
  interpretation: string;
  details: Record<string, any>;
}

export interface PolicyRecommendation {
  recommendation_id: string;
  policy_name: string;
  action_type: string;
  priority_level: string;
  headline: string;
  evidence_summary: string;
  causal_effect_magnitude: string;
  statistical_robustness: string;
  top_beneficiary_districts: string[];
  districts_with_uncertain_effects: string[];
  policy_caveats: string[];
  sdg_alignment: string;
}

export interface OverlapDiagnostics {
  has_sufficient_overlap: boolean;
  treated_min_ps: number;
  treated_max_ps: number;
  control_min_ps: number;
  control_max_ps: number;
  common_support_min: number;
  common_support_max: number;
  violations_count: number;
  treated_count: number;
  control_count: number;
  max_smd_before: number;
  max_smd_after?: number;
  balance_status: string;
  warning_message?: string;
  propensity_histogram?: {
    bin_edges: number[];
    treated_density: number[];
    control_density: number[];
    smd_before: Record<string, number>;
    smd_after: Record<string, number>;
  };
}

export interface AnalysisDetail {
  id: number;
  run_id: string;
  dataset_id: number;
  treatment_variable: string;
  outcome_variable: string;
  estimator_chosen: string;
  status: string;
  estimate_value?: number;
  standard_error?: number;
  ci_lower?: number;
  ci_upper?: number;
  p_value?: number;
  sample_size?: number;
  is_synthetic: boolean;
  summary_text?: string;
  adjustment_set: string[];
  overlap_diagnostics: OverlapDiagnostics;
  model_metadata?: Record<string, any>;
  treatment_effects: TreatmentEffect[];
  heterogeneous_effects: CATEObservation[];
  robustness_tests: RefutationTest[];
  recommendations: PolicyRecommendation[];
  created_at?: string;
}

export interface CounterfactualResult {
  district_id: string;
  district_name: string;
  target_year: number;
  policy_name: string;
  actual_treatment: number;
  simulated_treatment: number;
  treatment_variable?: string;
  outcome_variable?: string;
  outcome_unit?: string;
  dataset_name?: string;
  causal_model?: string;
  analysis_period?: string;
  actual_policy_active?: boolean;
  adjustment_variables?: string[];
  observed_outcome: number;
  counterfactual_outcome: number;
  outcome_with_policy?: number;
  outcome_without_policy?: number;
  absolute_difference?: number;
  effect_difference: number;
  percentage_change?: number | null;
  uncertainty_ci_lower: number;
  uncertainty_ci_upper: number;
  in_support_region: boolean;
  support_warning?: string;
  method_used: string;
  covariates_snapshot: Record<string, number>;
  comparability_note?: string;
  dml_ate?: number;
  dml_se?: number;
  dml_ci_lower?: number;
  dml_ci_upper?: number;
  dml_p_value?: number;
  dml_model_name?: string;
}

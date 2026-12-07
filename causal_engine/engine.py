"""
CAFE-MH Unified Causal Engine
Orchestrates DAG Identification, Estimators, Overlap Diagnostics, CATE, Counterfactuals, and Refutations.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any, Union
from causal_engine.schemas import (
    DAGDefinition,
    CausalEstimateResult,
    CounterfactualSimulationResult,
    PolicyRecommendation,
    RefutationResult
)
from causal_engine.dag import CausalGraph, build_default_maharashtra_dag
from causal_engine.overlap import OverlapAnalyzer
from causal_engine.estimators.ols import OLSEstimator
from causal_engine.estimators.propensity import PropensityEstimator
from causal_engine.estimators.did import DiDEstimator
from causal_engine.estimators.dml import DMLEstimator
from causal_engine.estimators.causal_forest import CausalForestEstimator
from causal_engine.counterfactual import CounterfactualEngine
from causal_engine.refutation.battery import RefutationBattery
from causal_engine.policy_insights import PolicyRecommendationEngine

class CAFEMHCausalEngine:
    """
    Main Research & Estimation Pipeline for CAFE-MH.
    """
    def __init__(self, random_state: int = 42):
        self.random_state = random_state
        self.dag = CausalGraph(build_default_maharashtra_dag())
        self.overlap_analyzer = OverlapAnalyzer()
        self.ols = OLSEstimator()
        self.propensity = PropensityEstimator()
        self.did = DiDEstimator()
        self.dml = DMLEstimator(random_state=random_state)
        self.causal_forest = CausalForestEstimator(random_state=random_state)
        self.counterfactual_engine = CounterfactualEngine(random_state=random_state)
        self.refutation_battery = RefutationBattery(random_state=random_state)

    def run_full_analysis(
        self,
        df: pd.DataFrame,
        treatment_col: str = "policy_treatment",
        outcome_col: str = "flood_damage",
        adjustment_cols: Optional[List[str]] = None,
        estimator_choice: str = "all",
        run_refutations: bool = True
    ) -> Dict[str, Any]:
        """
        Executes complete multi-method causal pipeline on the provided dataset.
        """
        if treatment_col not in df.columns:
            raise ValueError(f"DATA NOT READY: Treatment variable '{treatment_col}' not found in dataset columns: {list(df.columns)}")
        if outcome_col not in df.columns:
            raise ValueError(f"DATA NOT READY: Outcome variable '{outcome_col}' not found in dataset columns: {list(df.columns)}")

        readiness = self.validate_readiness(df, treatment_col, outcome_col)
        if readiness["status"] != "READY":
            raise ValueError(f"{readiness['status']}: {readiness['reason']}")

        # Drop rows with missing outcome or treatment (never fabricate)
        df = df[df[outcome_col].notna() & df[treatment_col].notna()].copy()

        if adjustment_cols is None:
            adjustment_cols = self.dag.get_backdoor_adjustment_set()
            
        # Filter available adjustment columns
        available_adjustments = [
            c for c in adjustment_cols
            if c in df.columns and c not in [treatment_col, outcome_col, "district_id", "year", "data_tier", "rainfall_source", "district_name", "division"]
        ]
        if not available_adjustments:
            # Fallback to numeric columns
            available_adjustments = [
                c for c in df.select_dtypes(include=[np.number]).columns
                if c not in [treatment_col, outcome_col, "district_id", "year"]
            ]
            
        # 1. Overlap Diagnostics
        diag, ps, in_support = self.overlap_analyzer.diagnose_overlap(
            df, treatment_col, available_adjustments
        )
        
        # 2. Run Estimators
        results: Dict[str, CausalEstimateResult] = {}
        
        # Double Machine Learning (DML)
        if estimator_choice in ["all", "dml"]:
            try:
                results["dml"] = self.dml.fit(df, treatment_col, outcome_col, available_adjustments)
            except Exception as e:
                results["dml"] = CausalEstimateResult(
                    estimator_name="DML_Random_Forest",
                    treatment_variable=treatment_col,
                    outcome_variable=outcome_col,
                    estimate=None,
                    standard_error=None,
                    ci_lower=None,
                    ci_upper=None,
                    p_value=None,
                    sample_size=len(df),
                    treated_units=0,
                    control_units=0,
                    adjustment_set=available_adjustments,
                    assumptions=[],
                    summary_text=f"Not estimable: {str(e)}"
                )
                
        # Causal Forest (Heterogeneity & CATE)
        if estimator_choice in ["all", "causal_forest"]:
            try:
                results["causal_forest"] = self.causal_forest.fit(
                    df, treatment_col, outcome_col, available_adjustments
                )
            except Exception as e:
                results["causal_forest"] = CausalEstimateResult(
                    estimator_name="CausalForest_GRF",
                    treatment_variable=treatment_col,
                    outcome_variable=outcome_col,
                    estimate=None,
                    standard_error=None,
                    ci_lower=None,
                    ci_upper=None,
                    p_value=None,
                    sample_size=len(df),
                    treated_units=0,
                    control_units=0,
                    adjustment_set=available_adjustments,
                    assumptions=[],
                    summary_text=f"Not estimable: {str(e)}"
                )
                
        # Difference-in-Differences (TWFE)
        if estimator_choice in ["all", "did"]:
            try:
                results["did"] = self.did.fit(df, treatment_col, outcome_col, available_adjustments)
            except Exception as e:
                results["did"] = CausalEstimateResult(
                    estimator_name="DiD_TwoWayFixedEffects",
                    treatment_variable=treatment_col,
                    outcome_variable=outcome_col,
                    estimate=None,
                    standard_error=None,
                    ci_lower=None,
                    ci_upper=None,
                    p_value=None,
                    sample_size=len(df),
                    treated_units=0,
                    control_units=0,
                    adjustment_set=available_adjustments,
                    assumptions=[],
                    summary_text=f"Not estimable: {str(e)}"
                )
                
        # Stabilized IPW
        if estimator_choice in ["all", "ipw"]:
            try:
                results["ipw"] = self.propensity.fit_ipw(df, treatment_col, outcome_col, available_adjustments)
            except Exception as e:
                results["ipw"] = CausalEstimateResult(
                    estimator_name="IPW_Stabilized",
                    treatment_variable=treatment_col,
                    outcome_variable=outcome_col,
                    estimate=None,
                    standard_error=None,
                    ci_lower=None,
                    ci_upper=None,
                    p_value=None,
                    sample_size=len(df),
                    treated_units=0,
                    control_units=0,
                    adjustment_set=available_adjustments,
                    assumptions=[],
                    summary_text=f"Not estimable: {str(e)}"
                )
                
        # Nearest-Neighbor PSM
        if estimator_choice in ["all", "psm"]:
            try:
                results["psm"] = self.propensity.fit_psm(df, treatment_col, outcome_col, available_adjustments)
            except Exception as e:
                results["psm"] = CausalEstimateResult(
                    estimator_name="PSM_1to1_NN",
                    treatment_variable=treatment_col,
                    outcome_variable=outcome_col,
                    estimate=None,
                    standard_error=None,
                    ci_lower=None,
                    ci_upper=None,
                    p_value=None,
                    sample_size=len(df),
                    treated_units=0,
                    control_units=0,
                    adjustment_set=available_adjustments,
                    assumptions=[],
                    summary_text=f"Not estimable: {str(e)}"
                )
                
        # Panel FE OLS
        if estimator_choice in ["all", "ols"]:
            try:
                results["ols"] = self.ols.fit(df, treatment_col, outcome_col, available_adjustments)
            except Exception as e:
                results["ols"] = CausalEstimateResult(
                    estimator_name="OLS_Panel_FE",
                    treatment_variable=treatment_col,
                    outcome_variable=outcome_col,
                    estimate=None,
                    standard_error=None,
                    ci_lower=None,
                    ci_upper=None,
                    p_value=None,
                    sample_size=len(df),
                    treated_units=0,
                    control_units=0,
                    adjustment_set=available_adjustments,
                    assumptions=[],
                    summary_text=f"Not estimable: {str(e)}"
                )
                
        # Select Primary result (prefer DML, fallback to first successfully fitted estimator)
        primary_result = None
        for preferred in ["dml", "causal_forest", "did", "ipw", "ols", "psm"]:
            if preferred in results and results[preferred].estimate is not None:
                primary_result = results[preferred]
                break
                
        if primary_result is None:
            primary_result = list(results.values())[0]
            
        # 3. Fit Counterfactual Engine
        try:
            self.counterfactual_engine.fit(df, treatment_col, outcome_col, available_adjustments)
        except Exception:
            pass
            
        # 4. Refutations
        refutations: List[RefutationResult] = []
        if run_refutations and primary_result.estimate is not None:
            try:
                refutations = self.refutation_battery.run_all(
                    df, treatment_col, outcome_col, available_adjustments, primary_result
                )
                primary_result.refutation_results = refutations
            except Exception as e:
                print("Refutation error:", e)
                
        # 5. Generate Evidence-Linked Policy Recommendation
        policy_name = "Flood Adaptation / Infrastructure Intervention"
        if "policy_name" in df.columns:
            policy_name = str(df["policy_name"].iloc[0])
            
        recommendation = None
        if primary_result.estimate is not None:
            recommendation = PolicyRecommendationEngine.generate_recommendation(
                policy_name=policy_name,
                estimate_res=primary_result,
                refutations=refutations
            )
            
        return {
            "primary_result": primary_result,
            "all_estimates": results,
            "overlap_diagnostics": diag,
            "refutations": refutations,
            "recommendation": recommendation,
            "dag_info": self.dag.to_json_dict(),
            "adjustment_set": available_adjustments
        }

    @staticmethod
    def validate_readiness(
        df: pd.DataFrame,
        treatment_col: str,
        outcome_col: str,
    ) -> Dict[str, Any]:
        """
        Pre-flight causal identification & data readiness check.
        Returns READY, DATA NOT READY, or NOT ESTIMABLE FOR CURRENT DESIGN.
        """
        if treatment_col not in df.columns or outcome_col not in df.columns:
            return {"status": "DATA NOT READY", "reason": f"Missing '{treatment_col}' or '{outcome_col}'."}
        valid = df[df[outcome_col].notna() & df[treatment_col].notna()]
        if len(valid) < 10:
            return {
                "status": "DATA NOT READY",
                "reason": f"Outcome '{outcome_col}' has only {len(valid)} verified non-null observations (minimum 10 required)."
            }
        t_vals = pd.to_numeric(valid[treatment_col], errors="coerce").dropna()
        if t_vals.nunique() < 2:
            return {
                "status": "NOT ESTIMABLE FOR CURRENT DESIGN",
                "reason": f"Treatment '{treatment_col}' has no variation (unique={t_vals.nunique()})."
            }
        n1 = int((t_vals == 1).sum()) if t_vals.nunique() == 2 else int((t_vals >= t_vals.median()).sum())
        n0 = int(len(t_vals) - n1)
        if n1 < 5 or n0 < 5:
            return {
                "status": "NOT ESTIMABLE FOR CURRENT DESIGN",
                "reason": f"Insufficient treated ({n1}) or control ({n0}) units for causal estimation."
            }
        return {"status": "READY", "valid_rows": int(len(valid)), "treated": n1, "control": n0, "reason": "All pre-flight checks passed."}

    @staticmethod
    def save_versioned_artifacts(
        analysis_output: Dict[str, Any],
        dataset_version: str = "2.0.0",
        is_synthetic: bool = False,
        limitations: Optional[List[str]] = None,
        artifacts_root: Optional[Any] = None,
    ) -> str:
        """Persists versioned causal results, diagnostics, and metadata under artifacts/."""
        import json
        import uuid
        from pathlib import Path
        from datetime import datetime, timezone

        root = Path(artifacts_root) if artifacts_root else (Path(__file__).resolve().parent.parent / "artifacts")
        for sub in ["causal_results", "causal_diagnostics", "counterfactuals", "metadata"]:
            (root / sub).mkdir(parents=True, exist_ok=True)

        primary = analysis_output["primary_result"]
        run_id = f"causal_{primary.treatment_variable}_{primary.outcome_variable}_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

        all_est_serialized = {}
        for k, v in analysis_output.get("all_estimates", {}).items():
            d = v.model_dump()
            d.pop("heterogeneous_effects", None)
            all_est_serialized[k] = d

        results_payload = {
            "run_id": run_id,
            "dataset_version": dataset_version,
            "is_synthetic": is_synthetic,
            "treatment_variable": primary.treatment_variable,
            "outcome_variable": primary.outcome_variable,
            "estimand": (primary.model_metadata or {}).get("estimand", "ATE"),
            "primary_result": primary.model_dump(exclude={"heterogeneous_effects"}),
            "estimators": all_est_serialized,
            "limitations": limitations or [
                "Observational causal estimates rely on unconfoundedness given observed covariates.",
                "Do not average estimators with different estimands (ATE vs ATT vs CATE).",
            ],
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        }
        diag_payload = {
            "run_id": run_id,
            "overlap_diagnostics": analysis_output["overlap_diagnostics"].model_dump() if analysis_output.get("overlap_diagnostics") else None,
            "refutations": [r.model_dump() for r in analysis_output.get("refutations", [])],
            "adjustment_set": analysis_output.get("adjustment_set", []),
        }
        meta_payload = {
            "run_id": run_id,
            "dataset_version": dataset_version,
            "is_synthetic": is_synthetic,
            "sample_size": primary.sample_size,
            "treated_units": primary.treated_units,
            "control_units": primary.control_units,
            "timestamp_utc": results_payload["timestamp_utc"],
        }
        with open(root / "causal_results" / f"{run_id}.json", "w", encoding="utf-8") as f:
            json.dump(results_payload, f, indent=2, default=str)
        with open(root / "causal_diagnostics" / f"{run_id}.json", "w", encoding="utf-8") as f:
            json.dump(diag_payload, f, indent=2, default=str)
        with open(root / "metadata" / f"{run_id}.json", "w", encoding="utf-8") as f:
            json.dump(meta_payload, f, indent=2, default=str)
        return run_id

    def simulate_district_counterfactual(
        self,
        district_id: str,
        district_name: str,
        target_year: int,
        policy_name: str,
        covariates: Dict[str, float],
        actual_treatment: int,
        simulated_treatment: int,
        observed_outcome: float
    ) -> CounterfactualSimulationResult:
        """Simulates specific counterfactual district scenario."""
        return self.counterfactual_engine.simulate(
            district_id=district_id,
            district_name=district_name,
            target_year=target_year,
            policy_name=policy_name,
            covariates=covariates,
            actual_treatment=actual_treatment,
            simulated_treatment=simulated_treatment,
            observed_outcome=observed_outcome
        )

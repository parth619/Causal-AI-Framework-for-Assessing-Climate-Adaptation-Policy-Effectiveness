"""
CAFE-MH Analysis Service
Orchestrates Causal Engine Execution, Data Loading, Model Fitting, and PostgreSQL/SQLite Database Persistence.
"""

import uuid
import json
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Any
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from fastapi import HTTPException

from backend.app.models.entities import (
    AnalysisRun, TreatmentEffect, HeterogeneousEffect, RobustnessRecord,
    PolicyRecommendationRecord, CounterfactualRecord, Dataset, Policy, District, AuditLog
)
from backend.app.schemas.api import AnalysisRunRequest, CounterfactualRequest
from causal_engine.engine import CAFEMHCausalEngine
from causal_engine.schemas import CausalEstimateResult, RefutationResult, PolicyRecommendation

class AnalysisService:
    @staticmethod
    def get_or_create_default_dataset(db: Session, is_demo_mode: bool = False) -> Dataset:
        """Retrieves or registers the base dataset in the database."""
        target_path = "data/real/cafe_mh_synthetic_complete_district_year_panel_2006_2025.csv" if is_demo_mode else "data/processed/master_district_year_panel.csv"
        alt_path = "data/processed/maharashtra_flood_synthetic_demo.csv" if is_demo_mode else "data/processed/maharashtra_flood_panel_real_observed.csv"
        dataset_id = "DS_DEMO_SYNTHETIC_MH_PANEL" if is_demo_mode else "DS_MASTER_PANEL_REAL_OBSERVED"
        
        # Ensure file exists
        if not Path(target_path).exists() and not Path(alt_path).exists():
            if is_demo_mode:
                from data.generator import generate_authoritative_datasets
                generate_authoritative_datasets()
            else:
                from data.pipeline_real_ingest import (
                    step1_create_immutable_raw_copies, build_comprehensive_district_mapping,
                    step2_process_rainfall_telemetry, step3_process_river_discharge_and_levels,
                    step4_process_dsa_tables, step5_process_policy_inventory,
                    step6_construct_master_panel, step7_generate_dataset_inventory
                )
                step1_create_immutable_raw_copies()
                dist_map = build_comprehensive_district_mapping()
                step2_process_rainfall_telemetry(dist_map)
                step3_process_river_discharge_and_levels(dist_map)
                step4_process_dsa_tables(dist_map)
                step5_process_policy_inventory(dist_map)
                step6_construct_master_panel()
                step7_generate_dataset_inventory()

        final_path = target_path if Path(target_path).exists() else alt_path
            
        ds = db.query(Dataset).filter(Dataset.dataset_id == dataset_id).first()
        if not ds:
            df = pd.read_csv(final_path)
            ds = Dataset(
                dataset_id=dataset_id,
                dataset_name="CAFE-MH Synthetic Demonstration Dataset (For Causal Algorithm Testing)" if is_demo_mode else "Maharashtra Flood & Policy Master Panel (Real Hydro-Meteorological Base)",
                category="MASTER_PANEL",
                publisher="CAFE-MH Research Simulation Engine" if is_demo_mode else "Water Resources Department / DES / IMD Maharashtra",
                official_source="Synthetic Structural Equation Model" if is_demo_mode else "India-WRIS / DES Statistical Abstract / IMD Portals",
                source_url="internal://cafe-mh/synthetic_demo" if is_demo_mode else "https://indiawris.gov.in/wris/ / https://des.maharashtra.gov.in",
                license="MIT Open Research License" if is_demo_mode else "Open Government Data License (OGDL) India",
                temporal_coverage="2006-2025 (20 Years)",
                geographic_coverage="Maharashtra, India (36 Districts)",
                resolution="District-Year",
                file_format="CSV",
                file_path=final_path,
                row_count=len(df),
                is_synthetic=is_demo_mode,
                synthetic_label="SYNTHETIC DEMONSTRATION DATA – NOT FOR RESEARCH RESULTS" if is_demo_mode else None,
                description="Standardized 36-district district-year panel covering meteorology, river hydrology, infrastructure, and policy exposure."
            )
            db.add(ds)
            db.commit()
            db.refresh(ds)
        elif ds.file_path != final_path:
            ds.file_path = final_path
            db.commit()
        return ds

    @staticmethod
    def run_causal_analysis(
        db: Session,
        request: AnalysisRunRequest,
        user_id: Optional[int] = None
    ) -> AnalysisRun:
        """
        Executes causal analysis on real or demo data and persists comprehensive records into PostgreSQL/SQLite.
        Strictly validates variables and data readiness before running.
        """
        # 1. Load dataset
        if request.dataset_id:
            dataset_record = db.query(Dataset).filter(Dataset.id == request.dataset_id).first()
        else:
            dataset_record = AnalysisService.get_or_create_default_dataset(db, is_demo_mode=request.is_demo_mode)
            
        df = pd.read_csv(dataset_record.file_path)
        
        # If the requested dataset is a raw sub-dataset (e.g. station telemetry) that lacks district-year panel variables,
        # automatically utilize the Master Analytical Panel which harmonizes all 17 datasets across 36 districts and 20 years.
        t_check = request.treatment_variable or "policy_treatment"
        y_check = request.outcome_variable or ("flood_damage" if request.is_demo_mode else "flood_damage_crore")
        if (t_check not in df.columns or y_check not in df.columns) and getattr(dataset_record, "category", "") != "MASTER_PANEL":
            master_ds = AnalysisService.get_or_create_default_dataset(db, is_demo_mode=request.is_demo_mode)
            if Path(master_ds.file_path).exists():
                master_df = pd.read_csv(master_ds.file_path)
                dataset_record = master_ds
                df = master_df

        # 2. Dynamic Variable Resolution & Validation
        treatment_var = request.treatment_variable
        outcome_var = request.outcome_variable
        
        # Alias handling: e.g. flood_damage -> flood_damage_crore if needed
        if outcome_var == "flood_damage" and "flood_damage" not in df.columns and "flood_damage_crore" in df.columns:
            outcome_var = "flood_damage_crore"
        elif outcome_var == "flood_damage_crore" and "flood_damage_crore" not in df.columns and "flood_damage" in df.columns:
            outcome_var = "flood_damage"
            
        # Set intelligent defaults if not provided
        if not treatment_var:
            if "policy_treatment" in df.columns:
                treatment_var = "policy_treatment"
            elif "irrigation_infrastructure_high" in df.columns:
                treatment_var = "irrigation_infrastructure_high"
            else:
                bin_candidates = [c for c in df.select_dtypes(include=[np.number]).columns if df[c].nunique() == 2]
                treatment_var = bin_candidates[0] if bin_candidates else None
                
        if not outcome_var:
            if "flood_damage_crore" in df.columns:
                outcome_var = "flood_damage_crore"
            elif "flood_damage" in df.columns:
                outcome_var = "flood_damage"
            elif "max_24h_rainfall_mm" in df.columns:
                outcome_var = "max_24h_rainfall_mm"
            elif "extreme_rainfall_events" in df.columns:
                outcome_var = "extreme_rainfall_events"
            else:
                num_candidates = [c for c in df.select_dtypes(include=[np.number]).columns if c != treatment_var]
                outcome_var = num_candidates[0] if num_candidates else None
        
        if not treatment_var or not outcome_var:
            avail_vars = [c for c in df.columns if c not in ['data_tier', 'rainfall_source', 'district_id', 'year', 'district_name', 'division']]
            raise HTTPException(
                status_code=422,
                detail=(
                    f"Causal analysis cannot run: Treatment or outcome variable was not selected.\n\n"
                    f"Available variables in {dataset_record.dataset_name}:\n" +
                    "\n".join([f"- {v}" for v in avail_vars])
                )
            )

        if treatment_var not in df.columns or outcome_var not in df.columns:
            missing = []
            if treatment_var not in df.columns:
                missing.append(f"Treatment variable '{treatment_var}'")
            if outcome_var not in df.columns:
                missing.append(f"Outcome variable '{outcome_var}'")
                
            avail_vars = [c for c in df.columns if c not in ['data_tier', 'rainfall_source', 'district_id', 'year', 'district_name', 'division']]
            error_msg = (
                f"Real causal analysis cannot be estimated because the required treatment/outcome variable is missing from the uploaded real datasets.\n\n"
                f"Missing:\n" + "\n".join([f"- {m}" for m in missing]) + "\n\n"
                f"Available variables in {dataset_record.dataset_name}:\n" + "\n".join([f"- {v}" for v in avail_vars])
            )
            raise HTTPException(status_code=422, detail=error_msg)
            
        # 3. Treatment and Outcome Data Quality Validation
        t_s = pd.to_numeric(df[treatment_var], errors='coerce').dropna()
        if t_s.nunique() < 2:
            raise HTTPException(
                status_code=422,
                detail=f"Treatment variable '{treatment_var}' has no variation (only {t_s.nunique()} unique value). Causal estimation requires both treated and comparison units."
            )
            
        y_s = pd.to_numeric(df[outcome_var], errors='coerce').dropna()
        if len(y_s) < 10:
            raise HTTPException(
                status_code=422,
                detail=f"Outcome variable '{outcome_var}' has fewer than 10 valid numeric observations ({len(y_s)} valid)."
            )
        if y_s.std() < 1e-6:
            raise HTTPException(
                status_code=422,
                detail=f"Outcome variable '{outcome_var}' has zero variance across the sample. Treatment effect is non-estimable."
            )
        
        # 4. Initialize Engine & Execute
        engine = CAFEMHCausalEngine()
        
        causal_output = engine.run_full_analysis(
            df=df,
            treatment_col=treatment_var,
            outcome_col=outcome_var,
            adjustment_cols=request.adjustment_set,
            estimator_choice=request.estimator,
            run_refutations=request.run_refutations
        )
        
        primary_res: CausalEstimateResult = causal_output["primary_result"]
        diag = causal_output["overlap_diagnostics"]
        rec = causal_output.get("recommendation")
        
        # Collect model metadata
        all_metadata = {}
        for est_k, est_r in causal_output["all_estimates"].items():
            if hasattr(est_r, "model_metadata") and est_r.model_metadata:
                all_metadata[est_k] = est_r.model_metadata
        if primary_res and primary_res.model_metadata:
            all_metadata["primary"] = primary_res.model_metadata

        # 5. Create AnalysisRun DB record
        run_uuid = f"run_{uuid.uuid4().hex[:12]}"
        analysis_run = AnalysisRun(
            run_id=run_uuid,
            user_id=user_id,
            dataset_id=dataset_record.id,
            treatment_variable=treatment_var,
            outcome_variable=outcome_var,
            adjustment_set=causal_output["adjustment_set"],
            estimator_chosen=primary_res.estimator_name if primary_res else "DML",
            status="COMPLETED",
            estimate_value=primary_res.estimate if primary_res else None,
            standard_error=primary_res.standard_error if primary_res else None,
            ci_lower=primary_res.ci_lower if primary_res else None,
            ci_upper=primary_res.ci_upper if primary_res else None,
            p_value=primary_res.p_value if primary_res else None,
            sample_size=primary_res.sample_size if primary_res else len(df),
            is_synthetic=dataset_record.is_synthetic,
            summary_text=primary_res.summary_text if primary_res else "Causal estimation finished.",
            overlap_diagnostics=diag.model_dump() if hasattr(diag, "model_dump") else {},
            model_metadata=all_metadata
        )
        db.add(analysis_run)
        db.flush()
        
        # 6. Persist all Treatment Effects
        for est_key, est_res in causal_output["all_estimates"].items():
            te = TreatmentEffect(
                analysis_run_id=analysis_run.id,
                estimator_name=est_res.estimator_name,
                estimate=est_res.estimate,
                standard_error=est_res.standard_error,
                ci_lower=est_res.ci_lower,
                ci_upper=est_res.ci_upper,
                p_value=est_res.p_value,
                t_stat=est_res.t_stat,
                sample_size=est_res.sample_size,
                status="ESTIMABLE" if est_res.estimate is not None else "NOT_ESTIMABLE",
                summary_text=est_res.summary_text
            )
            db.add(te)
            
        # 7. Persist Heterogeneous CATE Effects (from Causal Forest)
        cate_source = causal_output["all_estimates"].get("causal_forest", primary_res)
        if cate_source and cate_source.heterogeneous_effects:
            for cate_obs in cate_source.heterogeneous_effects:
                he = HeterogeneousEffect(
                    analysis_run_id=analysis_run.id,
                    district_id=cate_obs.district_id,
                    district_name=cate_obs.district_name,
                    cate_estimate=cate_obs.cate_estimate,
                    ci_lower=cate_obs.ci_lower,
                    ci_upper=cate_obs.ci_upper,
                    standard_error=cate_obs.standard_error,
                    treatment_status=cate_obs.treatment_status,
                    observed_outcome=cate_obs.observed_outcome,
                    counterfactual_outcome=cate_obs.counterfactual_outcome,
                    key_drivers=cate_obs.key_drivers
                )
                db.add(he)
                
        # 8. Persist Refutations
        for ref in causal_output["refutations"]:
            rob = RobustnessRecord(
                analysis_run_id=analysis_run.id,
                test_name=ref.test_name,
                test_type=ref.test_type,
                passed=ref.passed,
                status=ref.status,
                original_effect=ref.original_effect,
                refuted_effect=ref.refuted_effect,
                p_value=ref.p_value,
                e_value=ref.e_value,
                interpretation=ref.interpretation
            )
            db.add(rob)
            
        # 9. Persist Policy Recommendation
        if rec:
            rec_rec = PolicyRecommendationRecord(
                analysis_run_id=analysis_run.id,
                policy_name=rec.policy_name,
                action_type=rec.action_type,
                priority_level=rec.priority_level,
                headline=rec.headline,
                evidence_summary=rec.evidence_summary,
                causal_effect_magnitude=rec.causal_effect_magnitude,
                statistical_robustness=rec.statistical_robustness,
                top_beneficiary_districts=rec.top_beneficiary_districts,
                districts_with_uncertain_effects=rec.districts_with_uncertain_effects,
                policy_caveats=rec.policy_caveats,
                sdg_alignment=rec.sdg_alignment
            )
            db.add(rec_rec)
            
        # 10. Persist Audit Trail
        audit = AuditLog(
            user_id=user_id,
            action="CAUSAL_ANALYSIS_EXECUTED",
            resource_type="ANALYSIS_RUN",
            resource_id=run_uuid,
            details_json={
                "dataset_name": dataset_record.dataset_name,
                "is_synthetic": dataset_record.is_synthetic,
                "treatment_variable": treatment_var,
                "outcome_variable": outcome_var,
                "estimator_chosen": primary_res.estimator_name if primary_res else "DML",
                "estimate": primary_res.estimate if primary_res else None,
                "sample_size": len(df),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        )
        db.add(audit)
        
        db.commit()
        db.refresh(analysis_run)
        return analysis_run

    @staticmethod
    def simulate_counterfactual(
        db: Session,
        request: CounterfactualRequest
    ) -> Dict[str, Any]:
        """
        Runs interactive counterfactual simulation for a given district.
        """
        is_demo = request.is_demo_mode or False
        if request.dataset_id:
            ds = db.query(Dataset).filter(Dataset.id == request.dataset_id).first()
        else:
            ds = db.query(Dataset).filter(Dataset.dataset_id == ("DS_DEMO_SYNTHETIC_MH_PANEL" if is_demo else "DS_MASTER_PANEL_REAL_OBSERVED")).first()
        
        if not ds:
            ds = AnalysisService.get_or_create_default_dataset(db, is_demo_mode=is_demo)
            
        df = pd.read_csv(ds.file_path)
        
        dist_df = df[(df.get("district_id") == request.district_id) | (df.get("district_name") == request.district_id) | (df.get("district") == request.district_id)]
        if dist_df.empty:
            raise ValueError(f"District ID/Name '{request.district_id}' not found in master panel.")
            
        target_yr = request.target_year or 2024
        latest_row = dist_df[dist_df["year"] == target_yr]
        if latest_row.empty:
            latest_row = dist_df.iloc[-1:]
            
        row = latest_row.iloc[0]
        
        # Treatment and outcome resolution
        treatment_col = request.treatment_variable or ("policy_treatment" if "policy_treatment" in df.columns else ("irrigation_infrastructure_high" if "irrigation_infrastructure_high" in df.columns else list(df.select_dtypes(include=[np.number]).columns)[0]))
        if not request.is_demo_mode and request.outcome_variable in ("flood_damage_crore", "flood_damage"):
            raise ValueError("DATA NOT READY: Verified real flood_damage_crore observations are unavailable (0/720 in v2.0.0). Select a verified real outcome (e.g. max_24h_rainfall_mm, groundwater_level_m, extreme_rainfall_events) or switch to Demo Mode.")
        outcome_col = request.outcome_variable or ("flood_damage_crore" if (request.is_demo_mode and "flood_damage_crore" in df.columns) else ("flood_damage" if (request.is_demo_mode and "flood_damage" in df.columns) else ("max_24h_rainfall_mm" if "max_24h_rainfall_mm" in df.columns else list(df.select_dtypes(include=[np.number]).columns)[1])))
        
        if outcome_col == "flood_damage" and "flood_damage" not in df.columns and "flood_damage_crore" in df.columns:
            outcome_col = "flood_damage_crore"
        elif outcome_col == "flood_damage_crore" and "flood_damage_crore" not in df.columns and "flood_damage" in df.columns:
            outcome_col = "flood_damage"

        # Unit mapping (original verified source units, never converted)
        unit_map = {
            "flood_damage_crore": "units",
            "flood_damage": "Index (0–100 Scale)",
            "wris_actual_rainfall_mm": "mm",
            "max_24h_rainfall_mm": "mm",
            "extreme_rainfall_events": "days",
            "groundwater_level_m": "m",
            "river_discharge_mean_m3s_v2": "m³/s",
            "river_discharge_max_m3s_v2": "m³/s",
            "river_discharge_max_m3_s": "m³/s",
            "corrected_pct_flooded_area": "%",
            "annual_rainfall_mm": "mm",
            "crop_loss_crore": "units"
        }
        outcome_unit = unit_map.get(outcome_col, "Unit not verified")

        friendly_policies = {
            "policy_treatment": "All State Climate Adaptation Policies (Combined)",
            "jalyukta_shivar_active": "Jalyukta Shivar Abhiyan (JSA 1.0 & 2.0)",
            "atal_bhujal_active": "Atal Bhujal Yojana (ABY Groundwater Management)",
            "pmksy_wdc2_active": "PMKSY Watershed Development Component 2.0",
            "mumbai_stormwater_active": "BRIMSTOWAD / Mumbai Stormwater Drainage",
            "disaster_mitigation_active": "Statewide Flood Disaster Mitigation Program",
            "irrigation_infrastructure_high": "Minor Irrigation Infrastructure Expansion"
        }
        policy_display_name = friendly_policies.get(treatment_col, treatment_col.replace("_", " ").title())
        
        engine = CAFEMHCausalEngine()
        adjustments = [
            c for c in engine.dag.get_backdoor_adjustment_set()
            if c in df.columns and c not in [treatment_col, outcome_col, "district_id", "year"] and pd.api.types.is_numeric_dtype(df[c])
        ]
        
        covariates = {}
        for col in adjustments:
            if col in row and pd.notnull(row[col]):
                try:
                    covariates[col] = float(row[col])
                except Exception:
                    pass
                
        if request.custom_rainfall_anomaly_pct is not None:
            covariates["rainfall_anomaly_pct"] = request.custom_rainfall_anomaly_pct
            if "monsoon_rainfall_mm" in covariates:
                base_r = float(row.get("baseline_rainfall_mm", 1000.0))
                covariates["monsoon_rainfall_mm"] = base_r * (1.0 + request.custom_rainfall_anomaly_pct / 100.0)
                
        if request.custom_extreme_events is not None:
            covariates["extreme_rainfall_events"] = float(request.custom_extreme_events)
            
        engine.counterfactual_engine.fit(df, treatment_col, outcome_col, adjustments)
        
        actual_t_val = int(row.get(treatment_col, 0))
        sim_res = engine.simulate_district_counterfactual(
            district_id=request.district_id,
            district_name=str(row.get("district_name") or row.get("district") or request.district_id),
            target_year=int(row.get("year", target_yr)),
            policy_name=policy_display_name,
            covariates=covariates,
            actual_treatment=actual_t_val,
            simulated_treatment=request.simulated_treatment,
            observed_outcome=float(row.get(outcome_col, 25.0))
        )

        res_dict = sim_res.model_dump()
        
        # Populate Section 1-5 metadata
        res_dict["treatment_variable"] = treatment_col
        res_dict["outcome_variable"] = outcome_col
        res_dict["outcome_unit"] = outcome_unit
        res_dict["dataset_name"] = ds.dataset_name
        res_dict["causal_model"] = "T-Learner Dual Response Surfaces (Random Forest Regression with Support Boundary Verification)"
        res_dict["analysis_period"] = "2006–2025 (20 Years)"
        res_dict["actual_policy_active"] = bool(actual_t_val == 1)
        res_dict["adjustment_variables"] = adjustments

        # Retrieve DML ATE from database if available
        dml_record = (
            db.query(TreatmentEffect)
            .join(AnalysisRun)
            .filter(
                AnalysisRun.treatment_variable == treatment_col,
                AnalysisRun.outcome_variable == outcome_col,
                TreatmentEffect.estimator_name.ilike("%Double Machine Learning%")
            )
            .order_by(AnalysisRun.id.desc())
            .first()
        )
        if dml_record:
            res_dict["dml_ate"] = dml_record.estimate
            res_dict["dml_se"] = dml_record.standard_error
            res_dict["dml_ci_lower"] = dml_record.ci_lower
            res_dict["dml_ci_upper"] = dml_record.ci_upper
            res_dict["dml_p_value"] = dml_record.p_value
            res_dict["dml_model_name"] = "Double Machine Learning (Chernozhukov PLR)"
        else:
            # Check latest run
            latest_run = (
                db.query(AnalysisRun)
                .filter(AnalysisRun.treatment_variable == treatment_col, AnalysisRun.outcome_variable == outcome_col)
                .order_by(AnalysisRun.id.desc())
                .first()
            )
            if latest_run and latest_run.estimate_value is not None:
                res_dict["dml_ate"] = latest_run.estimate_value
                res_dict["dml_se"] = latest_run.standard_error
                res_dict["dml_ci_lower"] = latest_run.ci_lower
                res_dict["dml_ci_upper"] = latest_run.ci_upper
                res_dict["dml_p_value"] = latest_run.p_value
                res_dict["dml_model_name"] = latest_run.estimator_chosen or "Double Machine Learning (PLR)"

        # Comparability explanation
        if actual_t_val == 1:
            res_dict["comparability_note"] = (
                f"For {sim_res.district_name} in {sim_res.target_year}, the policy was actually ACTIVE (T=1). "
                f"The observed outcome ({sim_res.observed_outcome:.1f} {outcome_unit}) is the actual empirical historical record. "
                f"The counterfactual ({sim_res.outcome_without_policy:.1f} {outcome_unit}) is the estimated alternative under the no-policy condition (T=0) for the exact same district covariates."
            )
        else:
            res_dict["comparability_note"] = (
                f"For {sim_res.district_name} in {sim_res.target_year}, the policy was actually INACTIVE (T=0). "
                f"The observed outcome ({sim_res.observed_outcome:.1f} {outcome_unit}) is the historical baseline without policy. "
                f"The simulated with-policy outcome ({sim_res.outcome_with_policy:.1f} {outcome_unit}) is the model-estimated potential outcome Y(1) had the policy been active."
            )

        # Percentage change: only meaningful if baseline denominator > 0
        without_val = res_dict.get("outcome_without_policy", 0.0)
        with_val = res_dict.get("outcome_with_policy", 0.0)
        if without_val and without_val > 0.001:
            res_dict["percentage_change"] = round(((with_val - without_val) / without_val) * 100.0, 2)
        else:
            res_dict["percentage_change"] = None
        
        return res_dict

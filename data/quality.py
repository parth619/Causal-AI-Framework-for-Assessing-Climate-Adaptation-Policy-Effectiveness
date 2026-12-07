"""
CAFE-MH Pre-Analysis Data Quality & Integrity Validator
Assesses dataset health, missingness, outliers, and causal analysis readiness.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field

class DataQualityReport(BaseModel):
    total_rows: int
    total_districts: int
    district_list: List[str]
    year_range: List[int]
    is_balanced_panel: bool
    missingness_by_column: Dict[str, float]  # percentage
    max_missing_pct: float
    duplicate_records_count: int
    outlier_flags: Dict[str, int]
    treatment_distribution: Dict[str, int]
    treatment_prevalence_pct: float
    treated_districts_count: int
    untreated_districts_count: int
    is_suitable_for_causal_analysis: bool
    readiness_status: str = "READY"  # "READY", "DATA NOT READY", "NOT ESTIMABLE FOR CURRENT DESIGN"
    unit_validation_flags: Dict[str, int] = Field(default_factory=dict)
    mumbai_separated: bool = True
    data_quality_score: float  # 0 to 100
    quality_grade: str  # "EXCELLENT", "GOOD", "CAUTION", "UNSUITABLE"
    warnings: List[str] = Field(default_factory=list)
    dataset_metadata: Dict[str, Any] = Field(default_factory=dict)

class DataQualityValidator:
    """
    Performs thorough data auditing on Maharashtra district-year panels before model fitting.
    """
    @staticmethod
    def audit_dataset(
        df: pd.DataFrame,
        district_col: str = "district_id",
        year_col: str = "year",
        treatment_col: str = "policy_treatment",
        outcome_col: str = "flood_damage"
    ) -> DataQualityReport:
        warnings = []
        n_rows = len(df)
        
        # 1. District and Temporal Coverage
        districts = sorted(df[district_col].dropna().unique().tolist()) if district_col in df.columns else []
        years = sorted(df[year_col].dropna().unique().astype(int).tolist()) if year_col in df.columns else []
        n_districts = len(districts)
        
        expected_panel_rows = n_districts * len(years) if years and districts else 0
        is_balanced = (n_rows == expected_panel_rows) and expected_panel_rows > 0
        
        if not is_balanced:
            warnings.append(f"Unbalanced panel: Found {n_rows} rows vs expected {expected_panel_rows} for {n_districts} districts across {len(years)} years.")
            
        if n_districts < 36:
            warnings.append(f"Incomplete Maharashtra coverage: Found {n_districts} districts (expected 36).")
            
        # 2. Missingness Analysis
        missing_pcts = {}
        for col in df.columns:
            m_pct = float(round((df[col].isna().sum() / n_rows) * 100.0, 2))
            missing_pcts[col] = m_pct
            
        max_missing = max(missing_pcts.values()) if missing_pcts else 0.0
        if max_missing > 20.0:
            warnings.append(f"High missingness detected: Column '{max(missing_pcts, key=missing_pcts.get)}' has {max_missing}% missing values.")
            
        # 3. Duplicate Records
        dup_count = int(df.duplicated(subset=[district_col, year_col]).sum()) if (district_col in df.columns and year_col in df.columns) else 0
        if dup_count > 0:
            warnings.append(f"Duplicate district-year pairs detected: {dup_count} duplicated rows found.")
            
        # 4. Outlier Analysis (IQR Method on numeric columns)
        outlier_flags = {}
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if col in [year_col, treatment_col]:
                continue
            vals = df[col].dropna()
            if len(vals) > 10:
                q25, q75 = np.percentile(vals, 25), np.percentile(vals, 75)
                iqr = q75 - q25
                outliers = ((vals < (q25 - 2.5 * iqr)) | (vals > (q75 + 2.5 * iqr))).sum()
                if outliers > 0:
                    outlier_flags[col] = int(outliers)
                    
        # 4b. Physical Unit & Boundary Validation
        unit_flags: Dict[str, int] = {}
        unit_rules = {
            "annual_rainfall_mm": (0.0, 15000.0),
            "monsoon_rainfall_mm": (0.0, 15000.0),
            "wris_actual_rainfall_mm": (0.0, 15000.0),
            "groundwater_level_m": (0.0, 200.0),
            "river_discharge_mean_m3s_v2": (0.0, 200000.0),
            "river_discharge_mean_m3_s": (0.0, 200000.0),
            "corrected_pct_flooded_area": (0.0, 100.0),
            "flood_damage_crore": (0.0, 100000.0),
        }
        for col, (lo, hi) in unit_rules.items():
            if col in df.columns:
                vals = pd.to_numeric(df[col], errors="coerce").dropna()
                bad = int(((vals < lo) | (vals > hi)).sum())
                if bad > 0:
                    unit_flags[col] = bad
                    warnings.append(f"Unit/range violation in '{col}': {bad} values outside [{lo}, {hi}].")

        # 4c. Mumbai City vs Mumbai Suburban Separation Check
        mumbai_sep = True
        if "district_name" in df.columns:
            dnames = set(df["district_name"].dropna().astype(str))
            if "Mumbai" in dnames and "Mumbai Suburban" not in dnames:
                mumbai_sep = False
                warnings.append("Mumbai City and Mumbai Suburban appear collapsed into 'Mumbai'.")
        elif district_col in df.columns:
            dids = set(df[district_col].dropna().astype(str))
            if "MH_MUM" in dids and "MH_MSU" not in dids:
                mumbai_sep = False
                warnings.append("Mumbai City (MH_MUM) present without Mumbai Suburban (MH_MSU).")

        # 5. Treatment Distribution & Balance
        if treatment_col in df.columns:
            t_counts = df[treatment_col].value_counts().to_dict()
            t_1 = int(t_counts.get(1, 0))
            t_0 = int(t_counts.get(0, 0))
            t_prev = round((t_1 / (n_rows + 1e-6)) * 100.0, 2)
            
            # District-level treatment adoption
            treated_dists = df[df[treatment_col] == 1][district_col].nunique()
            untreated_dists = n_districts - treated_dists
            
            t_dist_dict = {"treated_observations": t_1, "control_observations": t_0}
            
            if t_1 < 10 or t_0 < 10:
                warnings.append("Severely unbalanced treatment: Insufficient treated or control observations for reliable inference.")
        else:
            t_dist_dict = {}
            t_prev = 0.0
            treated_dists = 0
            untreated_dists = n_districts
            warnings.append(f"Treatment column '{treatment_col}' not found.")
            
        # 6. Overall Suitability & Quality Score Calculation
        score = 100.0
        score -= min(30.0, max_missing * 1.5)
        score -= min(25.0, dup_count * 5.0)
        if not is_balanced:
            score -= 10.0
        if t_prev < 5.0 or t_prev > 95.0:
            score -= 25.0
        if n_districts < 30:
            score -= 15.0
            
        score = max(0.0, min(100.0, round(score, 1)))
        
        if score >= 85:
            grade = "EXCELLENT"
        elif score >= 70:
            grade = "GOOD"
        elif score >= 50:
            grade = "CAUTION"
        else:
            grade = "UNSUITABLE"
            
        # Check outcome availability for causal readiness
        outcome_valid_count = 0
        if outcome_col in df.columns:
            outcome_valid_count = int(pd.to_numeric(df[outcome_col], errors="coerce").dropna().shape[0])
        else:
            warnings.append(f"Outcome column '{outcome_col}' not found.")

        suitable = (score >= 50.0) and (dup_count == 0) and (t_1 >= 10 and t_0 >= 10) and (outcome_valid_count >= 10)
        if outcome_valid_count == 0:
            readiness_status = "DATA NOT READY"
            warnings.append(f"DATA NOT READY: Outcome '{outcome_col}' has 0 verified non-null observations.")
        elif not suitable:
            readiness_status = "NOT ESTIMABLE FOR CURRENT DESIGN"
        else:
            readiness_status = "READY"

        return DataQualityReport(
            total_rows=n_rows,
            total_districts=n_districts,
            district_list=districts,
            year_range=[int(min(years)), int(max(years))] if years else [],
            is_balanced_panel=is_balanced,
            missingness_by_column=missing_pcts,
            max_missing_pct=max_missing,
            duplicate_records_count=dup_count,
            outlier_flags=outlier_flags,
            treatment_distribution=t_dist_dict,
            treatment_prevalence_pct=t_prev,
            treated_districts_count=treated_dists,
            untreated_districts_count=untreated_dists,
            is_suitable_for_causal_analysis=suitable,
            readiness_status=readiness_status,
            unit_validation_flags=unit_flags,
            mumbai_separated=mumbai_sep,
            data_quality_score=score,
            quality_grade=grade,
            warnings=warnings,
            dataset_metadata={"columns": list(df.columns)}
        )

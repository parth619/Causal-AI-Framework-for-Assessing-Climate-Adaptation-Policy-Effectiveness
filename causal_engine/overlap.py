"""
CAFE-MH Overlap & Positivity Diagnostic Suite
Enforces Rosenbaum & Rubin (1983) Positivity Assumption and Covariate Balance Checks.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from causal_engine.schemas import OverlapDiagnostics

RISK_MAP = {
    "Low": 1.0,
    "Low-Moderate": 1.5,
    "Moderate": 2.0,
    "Moderate-High": 2.7,
    "High": 3.4,
    "Very High": 4.2
}

def clean_covariates_dataframe(df: pd.DataFrame, covariate_cols: List[str]) -> pd.DataFrame:
    """Converts categorical and string covariates to numeric representations and handles missing values."""
    X_clean = pd.DataFrame(index=df.index)
    for col in covariate_cols:
        if col not in df.columns:
            continue
        s = df[col]
        if s.dtype == object or isinstance(s.iloc[0] if len(s) > 0 else None, str):
            if col == "historical_flood_risk":
                s_num = s.map(RISK_MAP).fillna(2.0)
            else:
                s_num = pd.to_numeric(s, errors="coerce")
                if s_num.isna().all():
                    s_num = pd.Series(pd.factorize(s)[0], index=df.index).astype(float)
                else:
                    s_num = s_num.fillna(s_num.mean() if not pd.isna(s_num.mean()) else 0.0)
        else:
            s_num = pd.to_numeric(s, errors="coerce")
            mean_val = s_num.mean()
            s_num = s_num.fillna(mean_val if not pd.isna(mean_val) else 0.0)
        X_clean[col] = s_num
    return X_clean

class OverlapAnalyzer:
    """
    Computes Propensity Scores, checks Common Support Overlap,
    calculates Standardized Mean Differences (SMD), and detects Positivity Violations.
    """
    def __init__(self, trim_alpha: float = 0.01):
        self.trim_alpha = trim_alpha
        self.scaler = StandardScaler()
        self.ps_model = LogisticRegression(max_iter=1000, random_state=42)

    def fit_propensity_scores(
        self,
        df: pd.DataFrame,
        treatment_col: str,
        covariate_cols: List[str]
    ) -> np.ndarray:
        """Estimates propensity score P(T=1 | X)."""
        X = clean_covariates_dataframe(df, covariate_cols)
        if X.empty:
            return np.full(len(df), 0.5)
        X_scaled = self.scaler.fit_transform(X.values)
        T = df[treatment_col].values.astype(float)
        # If continuous treatment, binarize around median for propensity score modeling
        if len(np.unique(T)) > 2:
            T_bin = (T >= np.median(T)).astype(int)
        else:
            T_bin = (T == 1).astype(int)
            
        if len(np.unique(T_bin)) < 2:
            return np.full(len(df), 0.5)
            
        self.ps_model.fit(X_scaled, T_bin)
        ps = self.ps_model.predict_proba(X_scaled)[:, 1]
        return np.clip(ps, 1e-5, 1.0 - 1e-5)

    def calculate_smd(
        self,
        df: pd.DataFrame,
        treatment_col: str,
        covariate_cols: List[str],
        weights: Optional[np.ndarray] = None
    ) -> Dict[str, float]:
        """
        Calculates Standardized Mean Difference for each covariate:
        SMD = (mean_treated - mean_control) / sqrt((var_treated + var_control)/2)
        """
        X_clean = clean_covariates_dataframe(df, covariate_cols)
        T_raw = df[treatment_col].values.astype(float)
        T = (T_raw >= np.median(T_raw)).astype(bool) if len(np.unique(T_raw)) > 2 else (T_raw == 1)
        smd_dict = {}
        
        for col in covariate_cols:
            if col not in X_clean.columns:
                continue
            vals = X_clean[col].values.astype(float)
            if weights is None:
                mean_t = np.mean(vals[T]) if np.sum(T) > 0 else 0.0
                mean_c = np.mean(vals[~T]) if np.sum(~T) > 0 else 0.0
                var_t = np.var(vals[T], ddof=1) if np.sum(T) > 1 else 1.0
                var_c = np.var(vals[~T], ddof=1) if np.sum(~T) > 1 else 1.0
            else:
                w_t = weights[T] / np.sum(weights[T]) if np.sum(weights[T]) > 0 else weights[T]
                w_c = weights[~T] / np.sum(weights[~T]) if np.sum(weights[~T]) > 0 else weights[~T]
                mean_t = np.sum(vals[T] * w_t) if len(w_t) > 0 else 0.0
                mean_c = np.sum(vals[~T] * w_c) if len(w_c) > 0 else 0.0
                var_t = np.sum(w_t * (vals[T] - mean_t)**2) if len(w_t) > 0 else 1.0
                var_c = np.sum(w_c * (vals[~T] - mean_c)**2) if len(w_c) > 0 else 1.0
                
            pooled_sd = np.sqrt((var_t + var_c) / 2.0)
            if pooled_sd < 1e-6:
                smd = 0.0
            else:
                smd = abs(mean_t - mean_c) / pooled_sd
            smd_dict[col] = float(round(smd, 4))
            
        return smd_dict

    def diagnose_overlap(
        self,
        df: pd.DataFrame,
        treatment_col: str,
        covariate_cols: List[str]
    ) -> Tuple[OverlapDiagnostics, np.ndarray, np.ndarray]:
        """
        Evaluates propensity score distributions, common support boundary,
        and positivity compliance.
        """
        T_raw = df[treatment_col].values.astype(float)
        T = (T_raw >= np.median(T_raw)).astype(int) if len(np.unique(T_raw)) > 2 else (T_raw == 1).astype(int)
        ps = self.fit_propensity_scores(df, treatment_col, covariate_cols)
        
        ps_treated = ps[T == 1]
        ps_control = ps[T == 0]
        
        if len(ps_treated) == 0 or len(ps_control) == 0:
            diag = OverlapDiagnostics(
                has_sufficient_overlap=False,
                treated_min_ps=0.0,
                treated_max_ps=0.0,
                control_min_ps=0.0,
                control_max_ps=0.0,
                common_support_min=0.0,
                common_support_max=1.0,
                violations_count=len(df),
                treated_count=len(ps_treated),
                control_count=len(ps_control),
                max_smd_before=1.0,
                balance_status="UNACCEPTABLE",
                warning_message="Zero treated or control observations found in sample."
            )
            return diag, ps, np.ones(len(df), dtype=bool)
            
        t_min, t_max = float(np.min(ps_treated)), float(np.max(ps_treated))
        c_min, c_max = float(np.min(ps_control)), float(np.max(ps_control))
        
        cs_min = max(t_min, c_min)
        cs_max = min(t_max, c_max)
        
        in_support = (ps >= cs_min) & (ps <= cs_max)
        violations = int(np.sum(~in_support))
        
        smd_before = self.calculate_smd(df, treatment_col, covariate_cols)
        max_smd = max(smd_before.values()) if smd_before else 0.0
        
        p_t = np.mean(T)
        ipw_stabilized = np.where(T == 1, p_t / ps, (1.0 - p_t) / (1.0 - ps))
        
        smd_after = self.calculate_smd(df, treatment_col, covariate_cols, weights=ipw_stabilized)
        max_smd_after = max(smd_after.values()) if smd_after else 0.0
        
        has_overlap = (cs_min < cs_max) and (violations / len(df) <= 0.20) and (len(ps_treated) >= 5)
        
        if max_smd_after < 0.15 and has_overlap:
            status = "EXCELLENT"
            warning = None
        elif max_smd_after < 0.30 and has_overlap:
            status = "ACCEPTABLE"
            warning = "Moderate residual covariate imbalance after propensity weighting (SMD < 0.30)."
        elif has_overlap:
            status = "POOR"
            warning = "Substantial covariate imbalance remains (Max SMD > 0.30). Model results may be sensitive to specification."
        else:
            status = "UNACCEPTABLE"
            warning = "CAUSAL ESTIMATION UNRELIABLE: Severe lack of common support between treated and untreated units."
            
        bins = np.linspace(0, 1, 21)
        hist_t, _ = np.histogram(ps_treated, bins=bins, density=True)
        hist_c, _ = np.histogram(ps_control, bins=bins, density=True)
        
        hist_data = {
            "bin_edges": [float(b) for b in bins],
            "treated_density": [float(h) for h in hist_t],
            "control_density": [float(h) for h in hist_c],
            "smd_before": smd_before,
            "smd_after": smd_after
        }
        
        diag = OverlapDiagnostics(
            has_sufficient_overlap=has_overlap,
            treated_min_ps=round(t_min, 4),
            treated_max_ps=round(t_max, 4),
            control_min_ps=round(c_min, 4),
            control_max_ps=round(c_max, 4),
            common_support_min=round(cs_min, 4),
            common_support_max=round(cs_max, 4),
            violations_count=violations,
            treated_count=len(ps_treated),
            control_count=len(ps_control),
            max_smd_before=round(max_smd, 4),
            max_smd_after=round(max_smd_after, 4),
            balance_status=status,
            warning_message=warning,
            propensity_histogram=hist_data
        )
        
        return diag, ps, in_support

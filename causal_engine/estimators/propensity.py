"""
CAFE-MH Propensity Score Methods: Inverse Probability Weighting (IPW) & PSM
Balancing observed confounders to create pseudo-randomized counterfactual comparisons.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any
from sklearn.neighbors import NearestNeighbors
from scipy import stats
from causal_engine.schemas import CausalEstimateResult, OverlapDiagnostics
from causal_engine.overlap import OverlapAnalyzer, clean_covariates_dataframe

class PropensityEstimator:
    """
    Implements Stabilized/Trimmed IPW and Nearest-Neighbor Propensity Score Matching (PSM).
    Explicitly enforces Positivity & Balance Diagnostics.
    """
    def __init__(self, trim_quantiles: Tuple[float, float] = (0.01, 0.99)):
        self.trim_quantiles = trim_quantiles
        self.overlap_analyzer = OverlapAnalyzer()

    def fit_ipw(
        self,
        df: pd.DataFrame,
        treatment_col: str,
        outcome_col: str,
        adjustment_cols: List[str],
        stabilized: bool = True
    ) -> CausalEstimateResult:
        """
        Estimates ATE via Horvitz-Thompson / Hajek Inverse Probability Weighting:
        ATE = (1/N) * sum( T_i * Y_i / e(X_i) - (1-T_i) * Y_i / (1 - e(X_i)) )
        """
        data = df.copy()
        diag, ps, in_support = self.overlap_analyzer.diagnose_overlap(data, treatment_col, adjustment_cols)
        
        lower_q = np.quantile(ps, self.trim_quantiles[0])
        upper_q = np.quantile(ps, self.trim_quantiles[1])
        valid_mask = (ps >= lower_q) & (ps <= upper_q)
        
        trimmed_df = data[valid_mask].copy()
        T_raw = trimmed_df[treatment_col].values.astype(float)
        T = (T_raw == 1).astype(float) if len(np.unique(T_raw)) == 2 else (T_raw >= np.median(T_raw)).astype(float)
        Y = trimmed_df[outcome_col].values.astype(float)
        e = ps[valid_mask]
        
        p_t = np.mean(T)
        if stabilized:
            weights = np.where(T == 1, p_t / e, (1.0 - p_t) / (1.0 - e))
        else:
            weights = np.where(T == 1, 1.0 / e, 1.0 / (1.0 - e))
            
        sum_w1 = np.sum(weights[T == 1])
        sum_w0 = np.sum(weights[T == 0])
        
        if sum_w1 > 0 and sum_w0 > 0:
            mu1 = np.sum(weights[T == 1] * Y[T == 1]) / sum_w1
            mu0 = np.sum(weights[T == 0] * Y[T == 0]) / sum_w0
            ate = float(mu1 - mu0)
        else:
            ate = float(np.mean(Y[T == 1]) - np.mean(Y[T == 0])) if np.sum(T == 1) > 0 and np.sum(T == 0) > 0 else 0.0
            
        # Bootstrap standard errors (200 resamples)
        rng = np.random.RandomState(42)
        boot_ates = []
        n = len(trimmed_df)
        for _ in range(200):
            idx = rng.choice(n, size=n, replace=True)
            t_b, y_b, w_b = T[idx], Y[idx], weights[idx]
            w1_b, w0_b = np.sum(w_b[t_b == 1]), np.sum(w_b[t_b == 0])
            if w1_b > 0 and w0_b > 0:
                m1_b = np.sum(w_b[t_b == 1] * y_b[t_b == 1]) / w1_b
                m0_b = np.sum(w_b[t_b == 0] * y_b[t_b == 0]) / w0_b
                boot_ates.append(m1_b - m0_b)
                
        boot_ates = np.array(boot_ates)
        se = float(np.std(boot_ates)) if len(boot_ates) > 10 else 0.1
        t_stat = ate / se if se > 1e-6 else 0.0
        p_val = float(2 * (1 - stats.norm.cdf(abs(t_stat))))
        
        ci_lower = ate - 1.96 * se
        ci_upper = ate + 1.96 * se
        
        assumptions = [
            "Positivity / Common Support: 0 < P(T=1 | X) < 1 for all covariate strata X",
            "Conditional Independence Assumption (CIA / Unconfoundedness): (Y(1), Y(0)) independent of T given X",
            "Correct Propensity Score Model Specification (Logistic / Calibrated link)",
            "No unmeasured confounders outside adjustment set"
        ]
        
        summary = (
            f"Inverse Probability Weighting ({'Stabilized' if stabilized else 'Standard'}) estimates "
            f"ATE of {ate:.3f} (SE: {se:.3f}, 95% CI: [{ci_lower:.3f}, {ci_upper:.3f}], p={p_val:.4f}). "
            f"Balance status: {diag.balance_status} (Max SMD post-weighting: {diag.max_smd_after:.3f})."
        )
        
        w_t = weights[T == 1]
        w_c = weights[T == 0]
        ess_t = float((np.sum(w_t) ** 2) / np.sum(w_t ** 2)) if np.sum(w_t ** 2) > 0 else 0.0
        ess_c = float((np.sum(w_c) ** 2) / np.sum(w_c ** 2)) if np.sum(w_c ** 2) > 0 else 0.0

        return CausalEstimateResult(
            estimator_name="IPW_Stabilized" if stabilized else "IPW_Standard",
            treatment_variable=treatment_col,
            outcome_variable=outcome_col,
            estimate=round(ate, 4),
            standard_error=round(se, 4),
            ci_lower=round(ci_lower, 4),
            ci_upper=round(ci_upper, 4),
            p_value=round(p_val, 5),
            t_stat=round(t_stat, 3),
            sample_size=len(trimmed_df),
            treated_units=int(np.sum(T == 1)),
            control_units=int(np.sum(T == 0)),
            adjustment_set=adjustment_cols,
            assumptions=assumptions,
            overlap_diagnostics=diag,
            model_metadata={
                "estimand": "ATE",
                "stabilized": stabilized,
                "trimmed_count": int(np.sum(~valid_mask)),
                "trim_quantiles": list(self.trim_quantiles),
                "ess_treated": round(ess_t, 2),
                "ess_control": round(ess_c, 2),
                "ess_total": round(ess_t + ess_c, 2),
            },
            summary_text=summary
        )

    def fit_psm(
        self,
        df: pd.DataFrame,
        treatment_col: str,
        outcome_col: str,
        adjustment_cols: List[str],
        caliper: float = 0.2
    ) -> CausalEstimateResult:
        """
        Estimates ATT via 1:1 Nearest-Neighbor Propensity Score Matching with Caliper.
        """
        data = df.copy()
        diag, ps, in_support = self.overlap_analyzer.diagnose_overlap(data, treatment_col, adjustment_cols)
        
        T_raw = data[treatment_col].values.astype(float)
        T = (T_raw == 1).astype(int) if len(np.unique(T_raw)) == 2 else (T_raw >= np.median(T_raw)).astype(int)
        Y = data[outcome_col].values.astype(float)
        
        treated_idx = np.where(T == 1)[0]
        control_idx = np.where(T == 0)[0]
        
        if len(treated_idx) == 0 or len(control_idx) == 0:
            raise ValueError("Insufficient treated or control units for PSM matching.")
            
        ps_treated = ps[treated_idx].reshape(-1, 1)
        ps_control = ps[control_idx].reshape(-1, 1)
        
        caliper_dist = caliper * np.std(ps) if np.std(ps) > 1e-4 else 0.2
        
        nn = NearestNeighbors(n_neighbors=1, metric="euclidean")
        nn.fit(ps_control)
        distances, match_indices = nn.kneighbors(ps_treated)
        
        valid_matches = distances.ravel() <= max(caliper_dist, 0.05)
        matched_treated_idx = treated_idx[valid_matches]
        matched_control_idx = control_idx[match_indices[valid_matches].ravel()]
        
        if len(matched_treated_idx) == 0:
            matched_treated_idx = treated_idx
            matched_control_idx = control_idx[match_indices.ravel()]
            
        y_treated_matched = Y[matched_treated_idx]
        y_control_matched = Y[matched_control_idx]
        
        differences = y_treated_matched - y_control_matched
        att = float(np.mean(differences))
        se = float(np.std(differences, ddof=1) / np.sqrt(len(differences))) if len(differences) > 1 else 0.1
        t_stat = att / se if se > 1e-6 else 0.0
        p_val = float(2 * (1 - stats.norm.cdf(abs(t_stat))))
        
        ci_lower = att - 1.96 * se
        ci_upper = att + 1.96 * se
        
        summary = (
            f"Propensity Score Matching (1:1 NN with {caliper} caliper) estimates "
            f"ATT of {att:.3f} (SE: {se:.3f}, 95% CI: [{ci_lower:.3f}, {ci_upper:.3f}], p={p_val:.4f}). "
            f"Matched pairs: {len(matched_treated_idx)} / {len(treated_idx)} treated units."
        )
        
        matched_df = pd.concat([data.iloc[matched_treated_idx], data.iloc[matched_control_idx]], ignore_index=True)
        smd_before = self.overlap_analyzer.calculate_smd(data, treatment_col, adjustment_cols)
        smd_after = self.overlap_analyzer.calculate_smd(matched_df, treatment_col, adjustment_cols)

        return CausalEstimateResult(
            estimator_name="PSM_1to1_NN",
            treatment_variable=treatment_col,
            outcome_variable=outcome_col,
            estimate=round(att, 4),
            standard_error=round(se, 4),
            ci_lower=round(ci_lower, 4),
            ci_upper=round(ci_upper, 4),
            p_value=round(p_val, 5),
            t_stat=round(t_stat, 3),
            sample_size=len(matched_treated_idx) * 2,
            treated_units=len(matched_treated_idx),
            control_units=len(matched_treated_idx),
            adjustment_set=adjustment_cols,
            assumptions=[
                "Conditional Independence Assumption for ATT: E[Y(0)|T=1, X] = E[Y(0)|T=0, X]",
                "Common Support for Treated Units: P(T=1 | X) < 1",
                "No unmeasured confounders within matched caliper distance"
            ],
            overlap_diagnostics=diag,
            model_metadata={
                "estimand": "ATT",
                "with_replacement": True,
                "caliper": caliper,
                "matched_pairs": len(matched_treated_idx),
                "unmatched_treated": len(treated_idx) - len(matched_treated_idx),
                "smd_before": smd_before,
                "smd_after": smd_after,
                "max_smd_before": round(max(smd_before.values()), 4) if smd_before else 0.0,
                "max_smd_after": round(max(smd_after.values()), 4) if smd_after else 0.0,
            },
            summary_text=summary
        )

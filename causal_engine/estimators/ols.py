"""
CAFE-MH Baseline Estimator: Ordinary Least Squares (OLS) & Panel Fixed Effects
Benchmark comparison model with Robust & Clustered Standard Errors.
"""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from typing import Dict, List, Optional, Any
from scipy import stats
from causal_engine.schemas import CausalEstimateResult, OverlapDiagnostics
from causal_engine.overlap import clean_covariates_dataframe

class OLSEstimator:
    """
    Baseline OLS and Panel Fixed-Effects Estimator.
    Serves as an unadjusted or linearly-adjusted econometric reference benchmark.
    """
    def __init__(self, cluster_col: Optional[str] = "district_id"):
        self.cluster_col = cluster_col

    def fit(
        self,
        df: pd.DataFrame,
        treatment_col: str,
        outcome_col: str,
        adjustment_cols: List[str],
        include_district_fe: bool = True,
        include_year_fe: bool = True
    ) -> CausalEstimateResult:
        """
        Estimates Y = beta * T + gamma * X + alpha_district + delta_year + epsilon
        """
        data = df.copy()
        T_raw = data[treatment_col].values.astype(float)
        
        # Prepare feature matrix
        X_clean = clean_covariates_dataframe(data, adjustment_cols)
        X_df = pd.concat([pd.DataFrame({treatment_col: T_raw}, index=data.index), X_clean], axis=1)
        
        # Add Fixed Effects dummy variables if requested
        if include_district_fe and "district_id" in data.columns and data["district_id"].nunique() > 1:
            district_dummies = pd.get_dummies(data["district_id"], prefix="fe_dist", drop_first=True)
            X_df = pd.concat([X_df, district_dummies], axis=1)
            
        if include_year_fe and "year" in data.columns and data["year"].nunique() > 1:
            year_dummies = pd.get_dummies(data["year"], prefix="fe_yr", drop_first=True)
            X_df = pd.concat([X_df, year_dummies], axis=1)
            
        X = sm.add_constant(X_df.astype(float))
        y = data[outcome_col].values.astype(float)
        
        # Fit OLS
        model = sm.OLS(y, X)
        
        # Standard errors: Cluster by district if specified, else HC1 Huber-White robust
        if self.cluster_col and self.cluster_col in data.columns and data[self.cluster_col].nunique() > 5:
            results = model.fit(cov_type="cluster", cov_kwds={"groups": data[self.cluster_col]})
        else:
            results = model.fit(cov_type="HC1")
            
        estimate = float(results.params.get(treatment_col, 0.0))
        se = float(results.bse.get(treatment_col, 0.0))
        t_stat = float(results.tvalues.get(treatment_col, 0.0))
        p_val = float(results.pvalues.get(treatment_col, 1.0))
        
        ci_lower = estimate - 1.96 * se
        ci_upper = estimate + 1.96 * se
        
        treated_count = int((T_raw == 1).sum()) if len(np.unique(T_raw)) == 2 else int((T_raw >= np.median(T_raw)).sum())
        control_count = int((T_raw == 0).sum()) if len(np.unique(T_raw)) == 2 else int((T_raw < np.median(T_raw)).sum())
        
        assumptions = [
            "Linearity in parameters: E[Y | T, X] = alpha + beta * T + gamma'X",
            "Conditional Independence Assumption (CIA): No unobserved confounding conditional on X and FE",
            "No collider stratification bias in adjustment set",
            "Stable Unit Treatment Value Assumption (SUTVA): No interference between districts"
        ]
        
        summary = (
            f"Baseline OLS model estimates average treatment effect of {estimate:.3f} "
            f"(SE: {se:.3f}, 95% CI: [{ci_lower:.3f}, {ci_upper:.3f}], p={p_val:.4f}). "
            f"Note: OLS is a parametric benchmark and cannot adjust for complex non-linear confounding."
        )
        
        return CausalEstimateResult(
            estimator_name="OLS_Baseline" if not include_district_fe else "OLS_Panel_FE",
            treatment_variable=treatment_col,
            outcome_variable=outcome_col,
            estimate=round(estimate, 4),
            standard_error=round(se, 4),
            ci_lower=round(ci_lower, 4),
            ci_upper=round(ci_upper, 4),
            p_value=round(p_val, 5),
            t_stat=round(t_stat, 3),
            sample_size=len(data),
            treated_units=treated_count,
            control_units=control_count,
            adjustment_set=adjustment_cols,
            assumptions=assumptions,
            model_metadata={
                "r_squared": round(float(results.rsquared), 4) if hasattr(results, "rsquared") else None,
                "cov_type": str(getattr(results, "cov_type", "HC1")),
                "included_district_fe": include_district_fe,
                "included_year_fe": include_year_fe
            },
            summary_text=summary
        )

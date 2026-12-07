"""
CAFE-MH Counterfactual Analysis Engine
Simulates "What-If" Policy Intervention Scenarios Y(1) vs Y(0) with Support Range Checking.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Any, Tuple
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from causal_engine.schemas import CounterfactualSimulationResult
from causal_engine.overlap import clean_covariates_dataframe

class CounterfactualEngine:
    """
    Computes individual and district-level potential outcome counterfactuals:
    - Observed Y(actual)
    - Counterfactual Y(simulated)
    - Effect Difference: Y(simulated) - Y(actual)
    - Bounded Support Checking: Flags extrapolation when covariate profiles fall outside observed training domain.
    """
    def __init__(self, random_state: int = 42):
        self.random_state = random_state
        self.mu1_model = RandomForestRegressor(n_estimators=100, max_depth=6, random_state=random_state)
        self.mu0_model = RandomForestRegressor(n_estimators=100, max_depth=6, random_state=random_state + 1)
        self.scaler = StandardScaler()
        self.adjustment_cols: List[str] = []
        self.is_fitted = False
        self.support_ranges: Dict[str, Tuple[float, float]] = {}

    def fit(
        self,
        df: pd.DataFrame,
        treatment_col: str,
        outcome_col: str,
        adjustment_cols: List[str]
    ):
        """Fits potential outcome response surfaces mu1(X) = E[Y|T=1,X] and mu0(X) = E[Y|T=0,X]."""
        self.adjustment_cols = list(adjustment_cols)
        if outcome_col not in df.columns or treatment_col not in df.columns:
            raise ValueError(f"DATA NOT READY: Missing '{treatment_col}' or '{outcome_col}'.")
        data = df[df[outcome_col].notna() & df[treatment_col].notna()].copy()
        if len(data) < 10:
            raise ValueError(f"DATA NOT READY: Outcome '{outcome_col}' has only {len(data)} verified non-null rows.")
        
        X_clean = clean_covariates_dataframe(data, self.adjustment_cols)
        
        # Record observed covariate ranges for support checking
        for col in self.adjustment_cols:
            if col in X_clean.columns:
                vals = X_clean[col].values
                self.support_ranges[col] = (float(np.min(vals)), float(np.max(vals)))
            
        X = X_clean.values
        if X.shape[1] == 0:
            X = np.ones((len(data), 1))
            
        T_raw = data[treatment_col].values.astype(float)
        T = (T_raw == 1).astype(int) if len(np.unique(T_raw)) == 2 else (T_raw >= np.median(T_raw)).astype(int)
        Y = data[outcome_col].values.astype(float)
        
        X_scaled = self.scaler.fit_transform(X)
        
        # Fit mu1 on treated units
        if np.sum(T == 1) >= 5:
            self.mu1_model.fit(X_scaled[T == 1], Y[T == 1])
        else:
            self.mu1_model.fit(X_scaled, Y)
            
        # Fit mu0 on control units
        if np.sum(T == 0) >= 5:
            self.mu0_model.fit(X_scaled[T == 0], Y[T == 0])
        else:
            self.mu0_model.fit(X_scaled, Y)
            
        self.is_fitted = True

    def simulate(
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
        """
        Runs counterfactual prediction for a specific district scenario.
        """
        if not self.is_fitted:
            raise RuntimeError("CounterfactualEngine must be fitted before running simulations.")
            
        # Check support boundaries
        violations = []
        for col, val in covariates.items():
            if col in self.support_ranges:
                low, high = self.support_ranges[col]
                margin = (high - low) * 0.15
                if val < (low - margin) or val > (high + margin):
                    violations.append(f"{col} ({val}) is outside training range [{low:.1f}, {high:.1f}]")
                    
        in_support = len(violations) == 0
        warning = None if in_support else f"Extrapolation Warning: {'; '.join(violations[:2])}"
        
        # Prepare feature vector
        feat_vector = np.array([[covariates.get(col, 0.0) for col in self.adjustment_cols]])
        if feat_vector.shape[1] == 0:
            feat_vector = np.ones((1, 1))
        feat_scaled = self.scaler.transform(feat_vector)
        
        # Predict potential outcomes under both treatment regimes for the EXACT SAME covariate vector X
        pred_mu1 = max(0.0, float(self.mu1_model.predict(feat_scaled)[0]))
        pred_mu0 = max(0.0, float(self.mu0_model.predict(feat_scaled)[0]))

        # Exact Potential Outcomes: Y(1) from treatment response surface, Y(0) from control response surface
        outcome_with_policy = pred_mu1
        outcome_without_policy = pred_mu0

        # Targeted simulated scenario outcome
        cf_pred = outcome_with_policy if simulated_treatment == 1 else outcome_without_policy

        # Calculate uncertainty intervals across tree estimators for the simulated scenario
        tree_preds = []
        model = self.mu1_model if simulated_treatment == 1 else self.mu0_model
        for tree in model.estimators_:
            tree_preds.append(float(tree.predict(feat_scaled)[0]))
            
        tree_preds = np.array(tree_preds)
        se = float(np.std(tree_preds))
        ci_lower = max(0.0, cf_pred - 1.96 * se)
        ci_upper = cf_pred + 1.96 * se
        
        # Consistent Causal Difference relative to WITHOUT POLICY baseline (Y(0))
        abs_diff = outcome_with_policy - outcome_without_policy
        pct_change = (abs_diff / (outcome_without_policy + 1e-4)) * 100.0
        
        return CounterfactualSimulationResult(
            district_id=district_id,
            district_name=district_name,
            target_year=target_year,
            policy_name=policy_name,
            actual_treatment=actual_treatment,
            simulated_treatment=simulated_treatment,
            observed_outcome=round(observed_outcome, 3),
            counterfactual_outcome=round(cf_pred, 3),
            outcome_with_policy=round(outcome_with_policy, 3),
            outcome_without_policy=round(outcome_without_policy, 3),
            absolute_difference=round(abs_diff, 3),
            effect_difference=round(abs_diff, 3),
            percentage_change=round(pct_change, 2),
            uncertainty_ci_lower=round(ci_lower, 3),
            uncertainty_ci_upper=round(ci_upper, 3),
            in_support_region=in_support,
            support_warning=warning,
            method_used="T-Learner_RandomForest_ResponseSurface",
            covariates_snapshot={k: round(v, 2) for k, v in covariates.items()}
        )

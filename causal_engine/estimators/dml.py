"""
CAFE-MH Double Machine Learning (DML) / Orthogonal ML
Chernozhukov et al. (2018) Robinson-style residualized DML with K-Fold Cross-Fitting.
Prevents regularization bias and converges at root-N rate even with non-parametric nuisance learners.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Any, Tuple
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, RandomForestClassifier
from sklearn.model_selection import KFold
from sklearn.preprocessing import StandardScaler
from scipy import stats
from causal_engine.schemas import CausalEstimateResult, OverlapDiagnostics
from causal_engine.overlap import OverlapAnalyzer, clean_covariates_dataframe

class DMLEstimator:
    """
    Implements Double Machine Learning (DML) / Partially Linear Regression (PLR):
    
    Y = theta * T + g(X) + epsilon,   E[epsilon | T, X] = 0
    T = m(X) + eta,                   E[eta | X] = 0
    
    1. Split sample into K folds (cross-fitting).
    2. Fit nuisance functions g(X) = E[Y|X] and m(X) = E[T|X] on training folds.
    3. Compute out-of-fold residuals: Y_tilde = Y - g_hat(X), T_tilde = T - m_hat(X).
    4. Estimate theta by regressing Y_tilde on T_tilde using Neyman-orthogonal score:
       theta_hat = sum(T_tilde * Y_tilde) / sum(T_tilde^2)
    5. Compute asymptotic standard error:
       SE = sqrt( (1/N) * sum( (Y_tilde - theta_hat * T_tilde)^2 * T_tilde^2 ) / (sum(T_tilde^2)/N)^2 )
    """
    def __init__(
        self,
        n_folds: int = 5,
        nuisance_model: str = "random_forest",
        n_estimators: int = 100,
        random_state: int = 42
    ):
        self.n_folds = n_folds
        self.nuisance_model = nuisance_model
        self.n_estimators = n_estimators
        self.random_state = random_state
        self.overlap_analyzer = OverlapAnalyzer()

    def _get_regressor(self):
        if self.nuisance_model == "gradient_boosting":
            return GradientBoostingRegressor(
                n_estimators=self.n_estimators,
                max_depth=4,
                learning_rate=0.05,
                random_state=self.random_state
            )
        return RandomForestRegressor(
            n_estimators=self.n_estimators,
            max_depth=6,
            min_samples_leaf=3,
            random_state=self.random_state,
            n_jobs=-1
        )

    def _get_classifier(self):
        return RandomForestClassifier(
            n_estimators=self.n_estimators,
            max_depth=5,
            min_samples_leaf=3,
            random_state=self.random_state,
            n_jobs=-1
        )

    def fit(
        self,
        df: pd.DataFrame,
        treatment_col: str,
        outcome_col: str,
        adjustment_cols: List[str]
    ) -> CausalEstimateResult:
        data = df.copy()
        
        # Overlap diagnostics
        diag, ps, in_support = self.overlap_analyzer.diagnose_overlap(data, treatment_col, adjustment_cols)
        
        X_clean = clean_covariates_dataframe(data, adjustment_cols)
        X = X_clean.values
        T = data[treatment_col].values.astype(float)
        Y = data[outcome_col].values.astype(float)
        N = len(data)
        
        if X.shape[1] == 0:
            X = np.ones((N, 1))
            
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        Y_tilde = np.zeros(N)
        T_tilde = np.zeros(N)
        
        n_splits = min(self.n_folds, max(2, N // 10))
        kf = KFold(n_splits=n_splits, shuffle=True, random_state=self.random_state)
        
        for train_idx, val_idx in kf.split(X_scaled):
            X_train, X_val = X_scaled[train_idx], X_scaled[val_idx]
            Y_train, Y_val = Y[train_idx], Y[val_idx]
            T_train, T_val = T[train_idx], T[val_idx]
            
            # Model 1: Outcome nuisance learner E[Y | X]
            model_y = self._get_regressor()
            model_y.fit(X_train, Y_train)
            g_hat = model_y.predict(X_val)
            Y_tilde[val_idx] = Y_val - g_hat
            
            # Model 2: Treatment nuisance learner E[T | X]
            if len(np.unique(T_train)) == 2:
                model_t = self._get_classifier()
                model_t.fit(X_train, T_train.astype(int))
                m_hat = model_t.predict_proba(X_val)[:, 1]
            else:
                model_t = self._get_regressor()
                model_t.fit(X_train, T_train)
                m_hat = model_t.predict(X_val)
                
            T_tilde[val_idx] = T_val - m_hat
            
        # Chernozhukov DML point estimate
        denom = np.sum(T_tilde ** 2)
        if denom < 1e-8:
            raise ValueError("Zero residual variance in treatment after orthogonalization.")
            
        theta_hat = float(np.sum(T_tilde * Y_tilde) / denom)
        
        # Asymptotic variance via Neyman-orthogonal score
        residuals_score = Y_tilde - theta_hat * T_tilde
        sigma_sq = np.mean((residuals_score ** 2) * (T_tilde ** 2)) / ((denom / N) ** 2)
        se_asymp = float(np.sqrt(max(1e-8, sigma_sq / N)))

        # District-clustered SE for Neyman-orthogonal score if district_id available
        se_clustered = None
        if "district_id" in data.columns and data["district_id"].nunique() > 5:
            psi = residuals_score * T_tilde
            mean_t2 = denom / N
            clusters = data["district_id"].astype(str).values
            cluster_sums = pd.Series(psi).groupby(clusters).sum().values
            G = len(cluster_sums)
            cluster_var = np.sum(cluster_sums ** 2) / ((N * mean_t2) ** 2)
            # Small-sample G/(G-1) correction
            se_clustered = float(np.sqrt(max(1e-8, (G / max(1, G - 1)) * cluster_var)))

        se = se_clustered if se_clustered is not None else se_asymp
        
        ci_lower = theta_hat - 1.96 * se
        ci_upper = theta_hat + 1.96 * se
        t_stat = theta_hat / se if se > 1e-6 else 0.0
        p_val = float(2 * (1 - stats.norm.cdf(abs(t_stat))))
        
        assumptions = [
            "Unconfoundedness / Conditional Independence: (Y(1), Y(0)) indep T | X",
            "Neyman Orthogonality: Score function is first-order insensitive to nuisance estimation errors",
            "Cross-Fitting: Nuisance models trained on disjoint folds to prevent overfitting bias",
            "Nuisance Convergence Rate: Nuisance estimators achieve at least o_p(N^(-1/4)) error rate"
        ]
        
        summary = (
            f"Double Machine Learning (DML with {n_splits}-fold cross-fitting and {self.nuisance_model} nuisance learners) "
            f"estimates Average Treatment Effect of {theta_hat:.3f} "
            f"(SE: {se:.3f}, 95% CI: [{ci_lower:.3f}, {ci_upper:.3f}], p={p_val:.4f}). "
            f"Provides root-N consistent inference free of regularizer plug-in bias."
        )
        
        # Genuine Nuisance Model Diagnostics
        ss_tot_y = np.sum((Y - np.mean(Y)) ** 2) + 1e-8
        outcome_r2 = float(max(0.0, 1.0 - (np.sum(Y_tilde ** 2) / ss_tot_y)))
        outcome_rmse = float(np.sqrt(np.mean(Y_tilde ** 2)))
        
        ss_tot_t = np.sum((T - np.mean(T)) ** 2) + 1e-8
        treatment_r2 = float(max(0.0, 1.0 - (np.sum(T_tilde ** 2) / ss_tot_t)))

        return CausalEstimateResult(
            estimator_name=f"DML_{self.nuisance_model.title()}",
            treatment_variable=treatment_col,
            outcome_variable=outcome_col,
            estimate=round(theta_hat, 4),
            standard_error=round(se, 4),
            ci_lower=round(ci_lower, 4),
            ci_upper=round(ci_upper, 4),
            p_value=round(p_val, 5),
            t_stat=round(t_stat, 3),
            sample_size=N,
            treated_units=int(np.sum(T == 1)) if len(np.unique(T)) == 2 else int(np.sum(T >= np.median(T))),
            control_units=int(np.sum(T == 0)) if len(np.unique(T)) == 2 else int(np.sum(T < np.median(T))),
            adjustment_set=adjustment_cols,
            assumptions=assumptions,
            overlap_diagnostics=diag,
            model_metadata={
                "estimand": "ATE",
                "cross_fitting_folds": n_splits,
                "nuisance_model": self.nuisance_model,
                "n_estimators": self.n_estimators,
                "outcome_model_r2": round(outcome_r2, 4),
                "outcome_model_rmse": round(outcome_rmse, 4),
                "treatment_model_r2": round(treatment_r2, 4),
                "residual_t_variance": round(float(denom / N), 4),
                "se_asymptotic": round(se_asymp, 4),
                "se_clustered_district": round(se_clustered, 4) if se_clustered is not None else None,
            },
            summary_text=summary
        )

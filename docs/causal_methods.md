# CAFE-MH Causal Estimator Formulations & Mathematical Derivations

## 1. Double Machine Learning (DML / PLR)
Based on Chernozhukov et al. (2018), CAFE-MH implements the Partially Linear Regression (PLR) model:

$$Y = \theta_0 T + g_0(X) + U, \quad \mathbb{E}[U \mid T, X] = 0$$
$$T = m_0(X) + V, \quad \mathbb{E}[V \mid X] = 0$$

### Neyman Orthogonal Score Function
Standard plug-in estimators suffer from regularizer bias ($\sqrt{N}$ inconsistency) when using machine learning models $\hat{g}$ and $\hat{m}$. Double ML constructs an orthogonalized score $\psi(W; \theta, \eta)$:
$$\psi(W; \theta, \eta) = (Y - g(X) - \theta(T - m(X)))(T - m(X))$$

### K-Fold Cross-Fitting Algorithm
1. Partition the sample observations $\{1, \dots, N\}$ into $K=5$ disjoint folds $(I_k)_{k=1}^K$.
2. For each fold $k$, train nuisance functions on out-of-fold data $I_k^c$:
   $$\hat{g}_{-k} = \arg\min_g \sum_{i \in I_k^c} (Y_i - g(X_i))^2$$
   $$\hat{m}_{-k} = \arg\min_m \sum_{i \in I_k^c} (T_i - m(X_i))^2$$
3. Predict nuisance residuals on the held-out fold $I_k$:
   $$\tilde{Y}_i = Y_i - \hat{g}_{-k}(X_i), \quad \tilde{T}_i = T_i - \hat{m}_{-k}(X_i)$$
4. Compute the cross-fitted ATE estimate $\hat{\theta}$:
   $$\hat{\theta}_{\text{DML}} = \frac{\frac{1}{N} \sum_{i=1}^N \tilde{T}_i \tilde{Y}_i}{\frac{1}{N} \sum_{i=1}^N \tilde{T}_i^2}$$

---

## 2. Causal Forests (Generalized Random Forests)
Based on Athey, Tibshirani, and Wager (2019):
Causal trees recursively partition the covariate space $X$ to maximize treatment effect heterogeneity:
$$\hat{\tau}(x) = \sum_{i=1}^N \alpha_i(x) \frac{(T_i - \bar{T}_{\alpha})(Y_i - \bar{Y}_{\alpha})}{\sum_{j=1}^N \alpha_j(x) (T_j - \bar{T}_{\alpha})^2}$$
Where $\alpha_i(x)$ is the frequency of observation $i$ falling in the same leaf as $x$.

---

## 3. Difference-in-Differences (TWFE)
Two-Way Fixed Effects specification:
$$Y_{it} = \alpha_i + \gamma_t + \beta^{\text{DiD}} T_{it} + X_{it}' \delta + \epsilon_{it}$$
Where $\alpha_i$ is district fixed effects, $\gamma_t$ is year fixed effects, and standard errors are clustered at the district level.

---

## 4. Stabilized Inverse Probability Weighting (IPW)
$$w_i = T_i \frac{P(T=1)}{\hat{e}(X_i)} + (1-T_i) \frac{P(T=0)}{1-\hat{e}(X_i)}$$
$$\hat{\tau}_{\text{IPW}} = \frac{\sum_{i=1}^N w_i T_i Y_i}{\sum_{i=1}^N w_i T_i} - \frac{\sum_{i=1}^N w_i (1-T_i) Y_i}{\sum_{i=1}^N w_i (1-T_i)}$$

---

## 5. VanderWeele Sensitivity E-Value
For point estimate $RR$ and confidence limit $RR_{\text{limit}}$:
$$\text{E-Value} = RR + \sqrt{RR(RR - 1)}$$
Quantifies the minimum association strength that an unmeasured confounder must have with both treatment assignment and flood outcome to explain away the observed effect.

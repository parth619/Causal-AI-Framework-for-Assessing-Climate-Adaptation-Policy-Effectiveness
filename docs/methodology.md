# CAFE-MH Methodological & Identification Framework

## 1. Research Paradigm: Correlation vs. Causation
Standard machine learning models evaluate the conditional probability distribution:
$$\mathbb{E}[Y \mid T=1, X] - \mathbb{E}[Y \mid T=0, X]$$

In climate policy evaluation, this conditional difference is fundamentally confounded because districts that receive adaptation policies ($T=1$) systematically differ in hydrological vulnerability, historical flood experience, elevation, and urbanization from districts that do not ($T=0$).

**CAFE-MH** formulates the problem using the Neyman-Rubin Potential Outcomes Framework and Pearl's Structural Causal Models (SCMs):
- $Y_i(1)$: Potential flood damage in district $i$ under policy intervention.
- $Y_i(0)$: Potential flood damage in district $i$ in the absence of intervention.
- **Fundamental Problem of Causal Inference**: For any observed unit at time $t$, we observe only $Y_i = T_i Y_i(1) + (1-T_i) Y_i(0)$. The counterfactual outcome is unobserved.

The primary target causal parameter is the **Average Treatment Effect (ATE)**:
$$\tau_{\text{ATE}} = \mathbb{E}[Y(1) - Y(0)]$$

And the **Conditional Average Treatment Effect (CATE)** across heterogeneous district attributes $X=x$:
$$\tau(x) = \mathbb{E}[Y(1) - Y(0) \mid X=x]$$

---

## 2. Core Identification Assumptions

### Assumption 1: Stable Unit Treatment Value Assumption (SUTVA)
- **No Interference**: The potential outcomes of district $i$ are unaffected by the policy status of neighboring district $j$ ($Y_i(t_1, \dots, t_N) = Y_i(t_i)$).
- **No Variation in Treatment**: There are no hidden variations in the policy treatment specification.

### Assumption 2: Conditional Exchangeability / Unconfoundedness (Backdoor Criterion)
Conditional on the set of observed hydrological, demographic, and terrain confounders $Z$:
$$(Y(1), Y(0)) \perp\!\!\!\perp T \mid Z$$

### Assumption 3: Positivity / Common Support
Every district-year observation with characteristics $Z=z$ has a non-zero probability of both receiving and not receiving the policy:
$$0 < \epsilon \le P(T=1 \mid Z=z) \le 1 - \epsilon < 1, \quad \forall z \in \text{supp}(Z)$$

---

## 3. Structural Causal Graph & Backdoor Admissibility
Let $G = (V, E)$ represent the Directed Acyclic Graph governing Maharashtra flood dynamics.

- **Confounders $Z$ (Must Adjust)**: `monsoon_rainfall_mm`, `extreme_rainfall_events`, `historical_flood_risk`, `mean_elevation_m`, `coastal`, `population_density`, `urbanization_rate`.
- **Mediators $M$ (Must Exclude)**: `adaptation_infrastructure` (adjusting for mediators blocks direct policy pathways and biases the total causal effect).
- **Colliders $C$ (Must Exclude)**: `disaster_relief_allocation` (conditioning on common effects induces M-bias / Berkson's paradox).

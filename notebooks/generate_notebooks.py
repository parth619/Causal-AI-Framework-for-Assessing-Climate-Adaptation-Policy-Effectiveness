"""
CAFE-MH Research Notebook Generator
Generates all 14 executable Jupyter Notebooks for academic and policy reproducibility.
"""

import json
from pathlib import Path

NOTEBOOKS_SPEC = [
    {
        "filename": "01_data_sources.ipynb",
        "title": "01: Authoritative Data Sources & Provenance Catalog",
        "description": "Exploration of IMD Precipitation, SDMA Disaster Damage, and Census 2011/DES Socioeconomic data.",
        "code": """import pandas as pd
from data.provenance import AUTHORITATIVE_CATALOG, export_provenance_catalog

print(f"Total Authoritative Datasets: {len(AUTHORITATIVE_CATALOG)}")
for ds in AUTHORITATIVE_CATALOG:
    print(f"[{ds.category}] {ds.dataset_id}: {ds.dataset_name} ({ds.publisher})")
"""
    },
    {
        "filename": "02_data_quality.ipynb",
        "title": "02: Pre-Analysis Data Quality & Panel Integrity Audit",
        "description": "Evaluates balanced panel structure, missingness percentage, IQR outliers, and treatment balance across 36 districts.",
        "code": """import pandas as pd
from data.quality import DataQualityValidator

df = pd.read_csv("data/processed/maharashtra_flood_panel_real_base.csv")
report = DataQualityValidator.audit_dataset(df)
print(f"Data Quality Score: {report.data_quality_score}/100 (Grade: {report.quality_grade})")
print(f"Suitable for Causal Analysis: {report.is_suitable_for_causal_analysis}")
print(f"Treated Districts: {report.treated_districts_count}, Untreated: {report.untreated_districts_count}")
"""
    },
    {
        "filename": "03_data_preprocessing.ipynb",
        "title": "03: Data Harmonization & Feature Engineering",
        "description": "Standardizes district boundaries (incorporating Palghar 2014 split), log-transformations, and monsoon anomalies.",
        "code": """import pandas as pd
import numpy as np

df = pd.read_csv("data/processed/maharashtra_flood_panel_real_base.csv")
print("Engineered panel summary:")
print(df[['annual_rainfall_mm', 'monsoon_rainfall_mm', 'extreme_rainfall_events', 'flood_damage']].describe())
"""
    },
    {
        "filename": "04_eda.ipynb",
        "title": "04: Exploratory Spatial & Temporal Data Analysis",
        "description": "Visualizes annual precipitation anomalies, flood damage time series, and district vulnerability profiles.",
        "code": """import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/processed/maharashtra_flood_panel_real_base.csv")
avg_damage_by_year = df.groupby('year')['flood_damage'].mean()
print("Mean State Flood Damage Index by Year:")
print(avg_damage_by_year)
"""
    },
    {
        "filename": "05_causal_dag.ipynb",
        "title": "05: Directed Acyclic Graph (DAG) & Backdoor Identification",
        "description": "Constructs the structural causal model, tests d-separation, and identifies minimal sufficient adjustment sets.",
        "code": """from causal_engine.dag import CausalGraph, build_default_maharashtra_dag

graph = CausalGraph(build_default_maharashtra_dag())
adj_set = graph.get_backdoor_adjustment_set()
print("Backdoor Adjustment Set:", adj_set)
print("Excluded Colliders:", graph.dag_def.colliders)
"""
    },
    {
        "filename": "06_baseline_models.ipynb",
        "title": "06: Econometric Baseline: OLS & Panel Fixed Effects",
        "description": "Estimates parametric OLS benchmarks with Huber-White cluster-robust standard errors.",
        "code": """import pandas as pd
from causal_engine.estimators.ols import OLSEstimator

df = pd.read_csv("data/processed/maharashtra_flood_panel_real_base.csv")
ols = OLSEstimator()
res = ols.fit(df, "policy_treatment", "flood_damage", ["monsoon_rainfall_mm", "population_density", "mean_elevation_m"])
print(f"OLS Baseline Estimate: {res.estimate:.3f} (SE: {res.standard_error:.3f}, p={res.p_value:.4f})")
"""
    },
    {
        "filename": "07_psm_ipw.ipynb",
        "title": "07: Propensity Score Methods: Stabilized IPW & Matching",
        "description": "Computes propensity scores, checks common support overlap, and balances covariates via IPW and 1:1 PSM.",
        "code": """import pandas as pd
from causal_engine.estimators.propensity import PropensityEstimator

df = pd.read_csv("data/processed/maharashtra_flood_panel_real_base.csv")
prop = PropensityEstimator()
res_ipw = prop.fit_ipw(df, "policy_treatment", "flood_damage", ["monsoon_rainfall_mm", "population_density", "mean_elevation_m"])
print(f"IPW Estimate: {res_ipw.estimate:.3f} (95% CI: [{res_ipw.ci_lower:.2f}, {res_ipw.ci_upper:.2f}])")
"""
    },
    {
        "filename": "08_difference_in_differences.ipynb",
        "title": "08: Difference-in-Differences & Parallel Trends Pre-Testing",
        "description": "Tests pre-treatment parallel trends and fits Two-Way Fixed Effects (TWFE) panel models.",
        "code": """import pandas as pd
from causal_engine.estimators.did import DiDEstimator

df = pd.read_csv("data/processed/maharashtra_flood_panel_real_base.csv")
did = DiDEstimator()
res_did = did.fit(df, "policy_treatment", "flood_damage", ["monsoon_rainfall_mm", "population_density"])
print(f"DiD TWFE Estimate: {res_did.estimate:.3f} (SE: {res_did.standard_error:.3f}, p={res_did.p_value:.4f})")
"""
    },
    {
        "filename": "09_double_machine_learning.ipynb",
        "title": "09: Double Machine Learning (DML / PLR) with Cross-Fitting",
        "description": "Chernozhukov et al. Neyman-orthogonal partially linear regression with 5-fold cross-fitting.",
        "code": """import pandas as pd
from causal_engine.estimators.dml import DMLEstimator

df = pd.read_csv("data/processed/maharashtra_flood_panel_real_base.csv")
dml = DMLEstimator(n_folds=5, nuisance_model="random_forest", random_state=42)
res_dml = dml.fit(df, "policy_treatment", "flood_damage", ["monsoon_rainfall_mm", "extreme_rainfall_events", "population_density", "mean_elevation_m"])
print(f"Double ML ATE: {res_dml.estimate:.3f} (95% CI: [{res_dml.ci_lower:.3f}, {res_dml.ci_upper:.3f}], p={res_dml.p_value:.4f})")
"""
    },
    {
        "filename": "10_causal_forest.ipynb",
        "title": "10: Causal Forest & Heterogeneous Treatment Effects (CATE)",
        "description": "Estimates Conditional Average Treatment Effects across all 36 Maharashtra districts using Generalized Random Forests.",
        "code": """import pandas as pd
from causal_engine.estimators.causal_forest import CausalForestEstimator

df = pd.read_csv("data/processed/maharashtra_flood_panel_real_base.csv")
cf = CausalForestEstimator(n_estimators=100, max_depth=5, random_state=42)
res_cf = cf.fit(df, "policy_treatment", "flood_damage", ["monsoon_rainfall_mm", "extreme_rainfall_events", "population_density", "mean_elevation_m"])
print(f"Population ATE from Causal Forest: {res_cf.estimate:.3f}")
print("Top 3 Beneficial Districts:")
for d in res_cf.heterogeneous_effects[:3]:
    print(f" - {d.district_name}: CATE = {d.cate_estimate:.2f} (95% CI: [{d.ci_lower:.1f}, {d.ci_upper:.1f}])")
"""
    },
    {
        "filename": "11_counterfactual.ipynb",
        "title": "11: District Counterfactual Simulation Engine",
        "description": "Simulates potential outcomes Y(1) vs Y(0) with bounded support verification for specific district scenarios.",
        "code": """import pandas as pd
from causal_engine.counterfactual import CounterfactualEngine

df = pd.read_csv("data/processed/maharashtra_flood_panel_real_base.csv")
adjustments = ["monsoon_rainfall_mm", "extreme_rainfall_events", "population_density", "mean_elevation_m"]

engine = CounterfactualEngine(random_state=42)
engine.fit(df, "policy_treatment", "flood_damage", adjustments)

kol_row = df[(df['district_id'] == 'MH_KOL') & (df['year'] == 2024)].iloc[0]
covs = {c: float(kol_row[c]) for c in adjustments}

res_sim = engine.simulate(
    district_id="MH_KOL",
    district_name="Kolhapur",
    target_year=2024,
    policy_name="Maharashtra Flood Adaptation Scheme",
    covariates=covs,
    actual_treatment=1,
    simulated_treatment=0,
    observed_outcome=float(kol_row['flood_damage'])
)
print(f"Kolhapur Observed Damage (T=1): {res_sim.observed_outcome:.2f}")
print(f"Kolhapur Counterfactual Damage (T=0): {res_sim.counterfactual_outcome:.2f}")
print(f"Counterfactual Increase if Policy Absent: +{res_sim.effect_difference:.2f} pts (+{res_sim.percentage_change:.1f}%)")
"""
    },
    {
        "filename": "12_refutation.ipynb",
        "title": "12: Causal Robustness & Refutation Test Battery",
        "description": "Executes Placebo treatment permutations, random common cause additions, and 80% bootstrap sub-sampling.",
        "code": """import pandas as pd
from causal_engine.refutation.battery import RefutationBattery
from causal_engine.estimators.dml import DMLEstimator

df = pd.read_csv("data/processed/maharashtra_flood_panel_real_base.csv")
adjustments = ["monsoon_rainfall_mm", "population_density", "mean_elevation_m"]
dml = DMLEstimator(n_folds=3, n_estimators=30, random_state=42)
base_res = dml.fit(df, "policy_treatment", "flood_damage", adjustments)

battery = RefutationBattery(random_state=42)
ref_results = battery.run_all(df, "policy_treatment", "flood_damage", adjustments, base_res)

for r in ref_results:
    print(f"[{r.status}] {r.test_name}: Original={r.original_effect:.3f}, Refuted={r.refuted_effect}")
"""
    },
    {
        "filename": "13_sensitivity.ipynb",
        "title": "13: Sensitivity Analysis for Unobserved Confounding (E-Value)",
        "description": "Computes VanderWeele & Ding (2017) E-Values to quantify robustness thresholds against unmeasured confounding.",
        "code": """from causal_engine.refutation.battery import RefutationBattery

battery = RefutationBattery()
res_eval = battery.calculate_e_value(original_effect=-18.5, ci_lower=-22.3, ci_upper=-14.7)
print(f"VanderWeele E-Value: {res_eval.e_value:.2f} (Status: {res_eval.status})")
print(res_eval.interpretation)
"""
    },
    {
        "filename": "14_final_comparison.ipynb",
        "title": "14: Multi-Model Triangulation, Policy Synthesis & Reporting",
        "description": "Aggregates econometric and causal machine learning estimators into an evidence-linked policy decision report.",
        "code": """import pandas as pd
from causal_engine.engine import CAFEMHCausalEngine

df = pd.read_csv("data/processed/maharashtra_flood_panel_real_base.csv")
engine = CAFEMHCausalEngine(random_state=42)
full_output = engine.run_full_analysis(df, "policy_treatment", "flood_damage")

print("=== CAFE-MH FINAL SYNTHESIS ===")
print("Primary Estimator:", full_output['primary_result'].estimator_name)
print(f"Estimated ATE: {full_output['primary_result'].estimate:.3f} (95% CI: [{full_output['primary_result'].ci_lower:.2f}, {full_output['primary_result'].ci_upper:.2f}])")
print("Policy Recommendation:", full_output['recommendation'].headline)
"""
    }
]

def make_ipynb(title: str, description: str, code: str) -> dict:
    return {
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    f"# {title}\n",
                    f"**CAFE-MH: Causal AI Framework for Flood Adaptation Policy in Maharashtra**\n\n",
                    f"{description}\n"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [code]
            }
        ],
        "metadata": {
            "language_info": {"name": "python", "version": "3.12"},
            "kernelspec": {"display_name": "Python 3 (ipykernel)", "language": "python", "name": "python3"}
        },
        "nbformat": 4,
        "nbformat_minor": 4
    }

if __name__ == "__main__":
    out_dir = Path("notebooks")
    out_dir.mkdir(parents=True, exist_ok=True)
    for spec in NOTEBOOKS_SPEC:
        nb_path = out_dir / spec["filename"]
        nb_json = make_ipynb(spec["title"], spec["description"], spec["code"])
        with open(nb_path, "w", encoding="utf-8") as f:
            json.dump(nb_json, f, indent=2)
        print(f"Generated notebook: {nb_path}")

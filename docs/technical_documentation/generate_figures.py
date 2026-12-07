"""
Generates verified publication-grade matplotlib figures for CAFE-MH Technical Documentation
from actual processed datasets and saved JSON artifacts (read-only).
"""

import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent.parent
FIG_DIR = Path(__file__).resolve().parent / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.edgecolor": "#cbd5e1",
    "axes.linewidth": 0.8,
})


def fig1_panel_v2_coverage():
    df = pd.read_csv(ROOT / "data/processed/maharashtra_analytical_panel_v2.csv")
    cols = [
        ("district_id / geometry / policy", 720, "Verified / Registry"),
        ("corrected_pct_flooded_area", int(df["corrected_pct_flooded_area"].notna().sum()), "Static Remote Sensing"),
        ("census_2011_population", int(df["census_2011_population"].notna().sum()), "Census 2011 (35/36 dists)"),
        ("groundwater_level_m", int(df["groundwater_level_m"].notna().sum()), "WRIS Monthly (2007–2021)"),
        ("wris_actual_rainfall_mm", int(df["wris_actual_rainfall_mm"].notna().sum()), "WRIS Monthly (2011–2021)"),
        ("wris_rainfall_deviation_mm", int(df["wris_rainfall_deviation_mm"].notna().sum()), "WRIS Monthly (2014–2021)"),
        ("extreme_rainfall_events", int(df["extreme_rainfall_events"].notna().sum()), "IMD/WRIS Telemetry"),
        ("river_discharge_mean_m3s_v2", int(df["river_discharge_mean_m3s_v2"].notna().sum()), "WRD/CWC Daily (2016–2025)"),
        ("flood_damage_crore", int(df["flood_damage_crore"].notna().sum()), "Unverified (0/720)"),
    ]
    labels = [c[0] for c in cols][::-1]
    counts = [c[1] for c in cols][::-1]
    pcts = [c / 720.0 * 100.0 for c in counts]
    colors = ["#dc2626" if c == 0 else ("#0f766e" if c >= 500 else "#0284c7") for c in counts]

    fig, ax = plt.subplots(figsize=(8.2, 4.2), dpi=300)
    bars = ax.barh(labels, pcts, color=colors, height=0.62, edgecolor="#1e293b", linewidth=0.4)
    ax.set_xlim(0, 118)
    ax.set_xlabel("Observed Coverage (% of 720 District-Year Rows in Panel v2.0.0)")
    ax.set_title("Panel v2.0.0 Variable Coverage (36 Districts × 20 Years, 2006–2025)", fontsize=10, fontweight="bold", pad=10)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    for bar, cnt, pct in zip(bars, counts, pcts):
        ax.text(pct + 1.5, bar.get_y() + bar.get_height() / 2, f"{cnt}/720 ({pct:.1f}%)", va="center", fontsize=8.5, color="#1e293b")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_panel_v2_coverage.png", dpi=300)
    plt.close(fig)


def fig2_causal_groundwater_estimators():
    c_res = json.loads((ROOT / "artifacts/causal_results/causal_policy_treatment_groundwater_level_m_20261201_181057_e0885a.json").read_text())
    est_map = c_res["estimators"]
    order = [
        ("dml", "DML (Random Forest, n=510)"),
        ("causal_forest", "Causal Forest X-Learner (n=510)"),
        ("did", "DiD Two-Way FE (n=510)"),
        ("ols", "Panel FE OLS (n=510)"),
        ("psm", "PSM 1:1 Caliper (ATT, n=474)"),
        ("ipw", "IPW Stabilized (n=510)"),
    ]
    labels, ests, lows, highs, pvals = [], [], [], [], []
    for k, lbl in order[::-1]:
        e = est_map[k]
        labels.append(lbl)
        ests.append(e["estimate"])
        lows.append(e["estimate"] - e["ci_lower"])
        highs.append(e["ci_upper"] - e["estimate"])
        pvals.append(e["p_value"])

    fig, ax = plt.subplots(figsize=(8.2, 4.0), dpi=300)
    y_pos = np.arange(len(labels))
    colors = ["#b45309" if "IPW" in l else ("#0f766e" if p < 0.05 else "#334155") for l, p in zip(labels, pvals)]
    for i in range(len(labels)):
        ax.errorbar(
            ests[i], y_pos[i],
            xerr=[[lows[i]], [highs[i]]],
            fmt="o", color=colors[i], ecolor=colors[i], elinewidth=2, capsize=4, markersize=6
        )
        ax.text(ests[i] + highs[i] + 0.04, y_pos[i], f"{ests[i]:+.4f} m (p={pvals[i]:.4f})", va="center", fontsize=8.2, color="#1e293b")

    ax.axvline(0.0, color="#dc2626", linestyle="--", linewidth=1.1, label="Null Effect (0 m)")
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels)
    ax.set_xlim(-0.5, 1.75)
    ax.set_xlabel("Estimated Policy Effect on Groundwater Level (m, with 95% CI)")
    ax.set_title("V2.0.0 Causal Estimators: policy_treatment → groundwater_level_m", fontsize=10, fontweight="bold", pad=10)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig2_causal_groundwater_estimators.png", dpi=300)
    plt.close(fig)


def fig3_propensity_overlap_smd():
    diag = json.loads((ROOT / "artifacts/causal_diagnostics/causal_policy_treatment_groundwater_level_m_20261201_181057_e0885a.json").read_text())["overlap_diagnostics"]
    hist = diag["propensity_histogram"]
    edges = np.array(hist["bin_edges"])
    centers = (edges[:-1] + edges[1:]) / 2.0
    width = (edges[1] - edges[0]) * 0.42

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.8, 3.6), dpi=300)
    ax1.bar(centers - width / 2, hist["treated_density"], width=width, color="#0f766e", alpha=0.85, label="Treated (n=237)")
    ax1.bar(centers + width / 2, hist["control_density"], width=width, color="#64748b", alpha=0.80, label="Control (n=273)")
    ax1.set_xlabel("Propensity Score P(T=1 | X)")
    ax1.set_ylabel("Density")
    ax1.set_title("Propensity Score Common Support", fontweight="bold")
    ax1.legend(fontsize=8)
    ax1.grid(axis="y", linestyle="--", alpha=0.35)

    smd_b = hist["smd_before"]
    smd_a = hist["smd_after"]
    covs = list(smd_b.keys())
    y = np.arange(len(covs))
    ax2.barh(y + 0.18, [smd_b[c] for c in covs], height=0.34, color="#94a3b8", label="Before Weighting")
    ax2.barh(y - 0.18, [smd_a[c] for c in covs], height=0.34, color="#0f766e", label="After Weighting")
    ax2.axvline(0.10, color="#dc2626", linestyle="--", linewidth=1.0, label="SMD = 0.10 Threshold")
    ax2.set_yticks(y)
    ax2.set_yticklabels(covs, fontsize=8)
    ax2.set_xlabel("Absolute Standardized Mean Difference (SMD)")
    ax2.set_title("Covariate Balance (Before vs After)", fontweight="bold")
    ax2.legend(fontsize=7.5)
    ax2.grid(axis="x", linestyle="--", alpha=0.35)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_propensity_overlap_smd.png", dpi=300)
    plt.close(fig)


def fig4_predictive_models_comparison():
    gw = json.loads((ROOT / "artifacts/metrics/groundwater_level_m_regression_20261201_180210_d1e385.json").read_text())["models"]
    rn = json.loads((ROOT / "artifacts/metrics/wris_actual_rainfall_mm_regression_20261201_180158_1f0dce.json").read_text())["models"]
    ex_r = json.loads((ROOT / "artifacts/metrics/extreme_rainfall_events_regression_20261201_180217_9ad236.json").read_text())["models"]
    ex_c = json.loads((ROOT / "artifacts/metrics/extreme_rainfall_events_classification_20261201_180223_6a430e.json").read_text())["models"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.8, 3.6), dpi=300)

    targets = ["Groundwater\n(LightGBM)", "WRIS Rainfall\n(LightGBM)", "Extreme Rain\n(Random Forest)"]
    temporal_r2 = [
        gw["lightgbm_regressor"]["metrics"]["test_r2"],
        rn["lightgbm_regressor"]["metrics"]["test_r2"],
        ex_r["random_forest_regressor"]["metrics"]["test_r2"],
    ]
    group_r2 = [
        gw["lightgbm_regressor"]["metrics"]["group_cv_r2_mean"],
        rn["lightgbm_regressor"]["metrics"]["group_cv_r2_mean"],
        ex_r["random_forest_regressor"]["metrics"]["group_cv_r2_mean"],
    ]
    x = np.arange(len(targets))
    w = 0.34
    ax1.bar(x - w / 2, temporal_r2, width=w, color="#0284c7", label="Temporal Test R²")
    ax1.bar(x + w / 2, group_r2, width=w, color="#0f766e", label="5-Fold GroupKFold R²")
    ax1.axhline(0, color="#dc2626", linewidth=0.9, linestyle="--")
    ax1.set_xticks(x)
    ax1.set_xticklabels(targets, fontsize=8.5)
    ax1.set_ylabel("R² Score")
    ax1.set_title("V2.0.0 Regression Generalization", fontweight="bold")
    ax1.legend(fontsize=8)
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    ax1.set_ylim(-0.22, 0.72)
    for i, (t, g) in enumerate(zip(temporal_r2, group_r2)):
        ax1.text(i - w / 2, t + (0.025 if t >= 0 else -0.055), f"{t:.2f}", ha="center", fontsize=7.5)
        ax1.text(i + w / 2, g + (0.025 if g >= 0 else -0.055), f"{g:.2f}", ha="center", fontsize=7.5)

    cls_names = ["Logistic Reg.", "Random Forest", "LightGBM"]
    cls_keys = ["logistic_regression", "random_forest_classifier", "lightgbm_classifier"]
    acc = [ex_c[k]["metrics"]["test_accuracy"] for k in cls_keys]
    auc = [ex_c[k]["metrics"]["roc_auc"] for k in cls_keys]
    pr = [ex_c[k]["metrics"]["pr_auc"] for k in cls_keys]
    x2 = np.arange(len(cls_names))
    w2 = 0.25
    ax2.bar(x2 - w2, acc, width=w2, color="#334155", label="Accuracy")
    ax2.bar(x2, auc, width=w2, color="#0284c7", label="ROC-AUC")
    ax2.bar(x2 + w2, pr, width=w2, color="#0f766e", label="PR-AUC")
    ax2.set_ylim(0, 1.0)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(cls_names, fontsize=8.5)
    ax2.set_ylabel("Score")
    ax2.set_title("Extreme Rainfall Classification (n=238)", fontweight="bold")
    ax2.legend(fontsize=8)
    ax2.grid(axis="y", linestyle="--", alpha=0.35)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig4_predictive_models_comparison.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    fig1_panel_v2_coverage()
    fig2_causal_groundwater_estimators()
    fig3_propensity_overlap_smd()
    fig4_predictive_models_comparison()
    print("Generated all 4 figures in", FIG_DIR)

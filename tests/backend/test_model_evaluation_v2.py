"""
Tests for Phase 4 ModelEvaluationService v2.0.0 internal training,
data leakage prevention, missing-target handling, metrics, and artifact storage.
"""

import pytest
import pandas as pd
from pathlib import Path
from backend.app.services.model_evaluation_service import ModelEvaluationService


def test_v2_refuses_missing_target():
    df = pd.read_csv("data/processed/maharashtra_analytical_panel_v2.csv")
    with pytest.raises(ValueError, match="DATA NOT READY"):
        ModelEvaluationService.train_and_evaluate_v2(df, target_col="flood_damage_crore", task_type="regression")


def test_v2_regression_leakage_and_artifacts(tmp_path):
    df = pd.read_csv("data/processed/maharashtra_analytical_panel_v2.csv")
    res = ModelEvaluationService.train_and_evaluate_v2(
        df,
        target_col="groundwater_level_m",
        task_type="regression",
        artifacts_root=tmp_path,
    )
    run_id = res["run_id"]
    assert res["dataset_version"] == "2.0.0"
    assert res["sample_counts"]["total_valid"] == 510
    assert "groundwater_obs_count" not in res["features_used"]
    assert "flood_damage_crore" not in res["features_used"]
    assert "district_id" not in res["features_used"]

    # Check metrics
    lgb_m = res["models"]["lightgbm_regressor"]["metrics"]
    for k in ["train_r2", "test_r2", "adjusted_r2", "mae", "mse", "rmse", "group_cv_r2_mean"]:
        assert k in lgb_m

    # Check artifact persistence
    assert (tmp_path / "models" / run_id / "lightgbm_regressor.joblib").exists()
    assert (tmp_path / "metrics" / f"{run_id}.json").exists()
    assert (tmp_path / "metadata" / f"{run_id}.json").exists()
    assert (tmp_path / "prediction_results" / f"{run_id}.csv").exists()
    assert (tmp_path / "evaluation_plots" / f"{run_id}_actual_vs_pred.png").exists()


def test_v2_classification_metrics_and_artifacts(tmp_path):
    df = pd.read_csv("data/processed/maharashtra_analytical_panel_v2.csv")
    res = ModelEvaluationService.train_and_evaluate_v2(
        df,
        target_col="extreme_rainfall_events",
        task_type="classification",
        classification_threshold=5.0,
        artifacts_root=tmp_path,
    )
    run_id = res["run_id"]
    rf_m = res["models"]["random_forest_classifier"]["metrics"]
    for k in ["test_accuracy", "precision", "recall", "f1_score", "specificity", "roc_auc", "pr_auc", "confusion_matrix", "classification_report"]:
        assert k in rf_m
    assert 0.0 <= rf_m["roc_auc"] <= 1.0
    assert (tmp_path / "evaluation_plots" / f"{run_id}_roc.png").exists()

import json

import joblib
import pandas as pd

from src.schema import FEATURES
from src.train import train

MODEL_NAMES = {"Linear Regression", "Random Forest", "Tuned Random Forest"}


def test_training_writes_loadable_model_and_holdout_report(tmp_path):
    model_path = tmp_path / "model.joblib"
    report_path = tmp_path / "metrics.json"
    report = train(artifact_path=model_path, report_path=report_path)

    assert model_path.exists()
    assert report_path.exists()
    assert report["selected_model"] in MODEL_NAMES
    assert report["test_metrics"]["mae_minutes"] >= 0
    assert report["test_metrics"]["rmse_minutes"] >= report["test_metrics"]["mae_minutes"]
    saved_report = json.loads(report_path.read_text(encoding="utf-8"))
    assert saved_report["test_size"] == 200
    assert "validation_scores" in saved_report

    # Every trained model is kept, not only the selected one.
    samples = pd.read_csv(tmp_path / "sample_predictions.csv")
    for file_name in ("linear_regression", "random_forest", "tuned_random_forest"):
        model = joblib.load(tmp_path / f"{file_name}.joblib")
        assert len(model.predict(samples.loc[:, list(FEATURES)])) == len(samples)

    # The comparison table lists all three models, best first, and marks the chosen one.
    comparison = pd.read_csv(tmp_path / "model_comparison.csv")
    assert set(comparison["model"]) == MODEL_NAMES
    assert comparison["mae_minutes"].is_monotonic_increasing
    assert comparison.loc[comparison["selected"], "model"].tolist() == [report["selected_model"]]

    # The example predictions sit next to the real delivery times.
    assert len(samples) == 10
    assert "Actual_Delivery_Time_min" in samples.columns
    assert {f"{name} prediction" for name in MODEL_NAMES} <= set(samples.columns)

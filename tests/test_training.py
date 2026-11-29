import json

from src.train import train


def test_training_writes_loadable_model_and_holdout_report(tmp_path):
    model_path = tmp_path / "model.joblib"
    report_path = tmp_path / "metrics.json"
    report = train(artifact_path=model_path, report_path=report_path)

    assert model_path.exists()
    assert report_path.exists()
    assert report["selected_model"] in {"Linear Regression", "Random Forest", "Tuned Random Forest"}
    assert report["test_metrics"]["mae_minutes"] >= 0
    assert report["test_metrics"]["rmse_minutes"] >= report["test_metrics"]["mae_minutes"]
    saved_report = json.loads(report_path.read_text(encoding="utf-8"))
    assert saved_report["test_size"] == 200
    assert "validation_scores" in saved_report


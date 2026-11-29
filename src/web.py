"""Serve the supplied Minute pages and connect the estimator to its model."""

from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request, send_file

from src.predict import load_artifact, predict_minutes
from src.schema import FEATURES

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "delivery_time_model.joblib"
PAGES = ROOT / "design" / "pages"

ALLOWED_VALUES = {
    "Weather": {"Clear", "Rainy", "Foggy", "Snowy", "Windy"},
    "Traffic_Level": {"Low", "Medium", "High"},
    "Time_of_Day": {"Morning", "Afternoon", "Evening", "Night"},
    "Vehicle_Type": {"Bike", "Scooter", "Car"},
}
NUMERIC_LIMITS = {
    "Distance_km": (0.59, 19.99),
    "Preparation_Time_min": (5, 29),
    "Courier_Experience_yrs": (0, 9),
}


@lru_cache(maxsize=1)
def _artifact() -> dict[str, Any]:
    return load_artifact(MODEL_PATH)


def create_app() -> Flask:
    app = Flask(
        __name__,
        static_folder=str(ROOT / "static"),
        static_url_path="/static",
    )

    @app.get("/")
    def estimator_page():
        return send_file(PAGES / "estimator.html")

    @app.get("/route-breakdown")
    def route_breakdown_page():
        return send_file(PAGES / "route-breakdown.html")

    @app.get("/timing-factors")
    def timing_factors_page():
        return send_file(PAGES / "timing-factors.html")

    @app.get("/api/health")
    def health():
        if not MODEL_PATH.is_file():
            return jsonify({"status": "model_missing", "message": "Run python -m src.train first."}), 503
        try:
            artifact = _artifact()
        except (OSError, ValueError) as error:
            return jsonify({"status": "model_invalid", "message": str(error)}), 503
        return jsonify({"status": "ready", "model": artifact["model_name"]})

    @app.post("/api/predict")
    def predict():
        values = request.get_json(silent=True)
        if not isinstance(values, dict):
            return jsonify({"error": "Send the order details as a JSON object."}), 400

        missing = sorted(set(FEATURES) - set(values))
        if missing:
            return jsonify({"error": f"Missing model inputs: {', '.join(missing)}."}), 400

        clean_values: dict[str, Any] = {}
        for name, (minimum, maximum) in NUMERIC_LIMITS.items():
            value = values[name]
            if isinstance(value, bool):
                return jsonify({"error": f"{name} must be a number."}), 400
            try:
                number = float(value)
            except (TypeError, ValueError):
                return jsonify({"error": f"{name} must be a number."}), 400
            if not math.isfinite(number) or not minimum <= number <= maximum:
                return jsonify({"error": f"{name} must be between {minimum:g} and {maximum:g}."}), 400
            clean_values[name] = number

        for name, options in ALLOWED_VALUES.items():
            value = values[name]
            if not isinstance(value, str) or value not in options:
                return jsonify({"error": f"{name} must be one of: {', '.join(sorted(options))}."}), 400
            clean_values[name] = value

        try:
            artifact = _artifact()
            estimate = predict_minutes(artifact, clean_values)
        except (OSError, ValueError, KeyError) as error:
            return jsonify({"error": f"The model could not make an estimate: {error}"}), 503

        mae = float(artifact["test_metrics"]["mae_minutes"])
        return jsonify(
            {
                "estimate_minutes": round(estimate, 1),
                "lower_minutes": round(max(1.0, estimate - mae)),
                "upper_minutes": round(estimate + mae),
                "test_mae_minutes": round(mae, 1),
                "model_name": artifact["model_name"],
            }
        )

    return app

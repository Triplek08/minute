"""Load the saved model and make delivery-time estimates."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from src.schema import FEATURES


def load_artifact(path: str | Path) -> dict[str, Any]:
    artifact = joblib.load(path)
    if not isinstance(artifact, dict) or "model" not in artifact:
        raise ValueError("The model file is invalid. Rebuild it with python -m src.train.")
    return artifact


def predict_many(artifact: dict[str, Any], rows: list[dict[str, Any]]) -> list[float]:
    """Estimate delivery minutes for several orders at once."""
    for values in rows:
        missing = set(FEATURES) - set(values)
        if missing:
            raise ValueError(f"Missing prediction inputs: {sorted(missing)}")
    frame = pd.DataFrame([{feature: values[feature] for feature in FEATURES} for values in rows], columns=FEATURES)
    return [max(0.0, float(minutes)) for minutes in artifact["model"].predict(frame)]


def predict_minutes(artifact: dict[str, Any], values: dict[str, Any]) -> float:
    """Estimate delivery minutes for one order."""
    return predict_many(artifact, [values])[0]

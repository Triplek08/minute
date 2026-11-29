"""Input validation and inference helpers shared by the Streamlit app."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from src.schema import FEATURES


def load_artifact(path: str | Path) -> dict[str, Any]:
    artifact = joblib.load(path)
    if not isinstance(artifact, dict) or "model" not in artifact:
        raise ValueError("The model file is invalid. Rebuild it with `python -m src.train`.")
    return artifact


def predict_minutes(artifact: dict[str, Any], values: dict[str, Any]) -> float:
    missing = set(FEATURES) - set(values)
    if missing:
        raise ValueError(f"Missing prediction inputs: {sorted(missing)}")
    row = pd.DataFrame([{feature: values[feature] for feature in FEATURES}], columns=FEATURES)
    prediction = float(artifact["model"].predict(row)[0])
    return max(0.0, prediction)

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LinearRegression

from src.predict import predict_minutes
from src.schema import FEATURES, TARGET
from src.train import DEFAULT_DATA, build_pipeline, load_dataset


def example_row() -> dict:
    return {
        "Distance_km": 4.2,
        "Preparation_Time_min": 12,
        "Courier_Experience_yrs": 4,
        "Weather": "Clear",
        "Traffic_Level": "Medium",
        "Time_of_Day": "Evening",
        "Vehicle_Type": "Bike",
    }


def test_raw_data_has_expected_schema_and_clean_target():
    data = load_dataset(DEFAULT_DATA)
    assert len(data) == 1000
    assert set(FEATURES + (TARGET,)).issubset(data.columns)
    assert "Order_ID" not in data.columns
    assert data[TARGET].notna().all()
    assert (data[TARGET] > 0).all()


def test_pipeline_imputes_missing_values_and_accepts_unknown_categories():
    data = load_dataset(DEFAULT_DATA)
    X = data.loc[:, FEATURES].copy()
    y = data[TARGET]
    X.iloc[0, X.columns.get_loc("Weather")] = None
    pipeline = build_pipeline(LinearRegression()).fit(X, y)

    row = example_row()
    row["Weather"] = "Hail"  # unseen during fit; encoder must not crash
    prediction = pipeline.predict(pd.DataFrame([row]))[0]
    assert np.isfinite(prediction)


def test_prediction_requires_every_feature():
    artifact = {"model": build_pipeline(LinearRegression())}
    with pytest.raises(ValueError, match="Missing prediction inputs"):
        predict_minutes(artifact, {"Distance_km": 2})


def test_prediction_helper_returns_nonnegative_minutes():
    data = load_dataset(DEFAULT_DATA)
    pipeline = build_pipeline(LinearRegression()).fit(data.loc[:, FEATURES], data[TARGET])
    prediction = predict_minutes({"model": pipeline}, example_row())
    assert prediction >= 0


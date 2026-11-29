"""Train a few models, compare their scores, and save the best one."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, RandomizedSearchCV, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.schema import CATEGORICAL_FEATURES, FEATURES, ID_COLUMNS, NUMERIC_FEATURES, REQUIRED_COLUMNS, TARGET

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / "data" / "raw" / "Food_Delivery_Times.csv"
DEFAULT_ARTIFACT = ROOT / "models" / "delivery_time_model.joblib"
DEFAULT_REPORT = ROOT / "reports" / "model_metrics.json"
RANDOM_STATE = 42
SAMPLE_PREDICTION_ROWS = 10


def load_dataset(path: str | Path = DEFAULT_DATA) -> pd.DataFrame:
    """Load the raw CSV, remove ID-only columns, and validate usable records."""
    frame = pd.read_csv(path)
    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(frame.columns))
    if missing_columns:
        raise ValueError(f"Dataset is missing required columns: {missing_columns}")

    frame = frame.drop(columns=[column for column in ID_COLUMNS if column in frame.columns])
    frame[TARGET] = pd.to_numeric(frame[TARGET], errors="coerce")
    frame = frame.dropna(subset=[TARGET]).copy()
    frame = frame.drop_duplicates(subset=list(REQUIRED_COLUMNS)).reset_index(drop=True)
    if frame.empty:
        raise ValueError("No rows with a numeric delivery-time target were found.")
    if (frame[TARGET] <= 0).any():
        raise ValueError("Delivery_Time_min must contain only positive values.")
    if (pd.to_numeric(frame["Distance_km"], errors="coerce") <= 0).any():
        raise ValueError("Distance_km must contain only positive values.")
    return frame


def build_preprocessor(
    numeric_columns: tuple[str, ...] = NUMERIC_FEATURES,
    categorical_columns: tuple[str, ...] = CATEGORICAL_FEATURES,
) -> ColumnTransformer:
    numeric = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("numeric", numeric, list(numeric_columns)),
            ("categorical", categorical, list(categorical_columns)),
        ],
        remainder="drop",
    )


def build_pipeline(estimator: Any) -> Pipeline:
    return Pipeline(
        steps=[("preprocessor", build_preprocessor()), ("model", estimator)]
    )


def score_predictions(actual: pd.Series, predicted: np.ndarray) -> dict[str, float]:
    return {
        "mae_minutes": float(mean_absolute_error(actual, predicted)),
        "rmse_minutes": float(np.sqrt(mean_squared_error(actual, predicted))),
        "r2": float(r2_score(actual, predicted)),
    }


def split_rows(X: pd.DataFrame, y: pd.Series) -> dict[str, tuple[pd.DataFrame, pd.Series]]:
    """Split the rows into 640 for training, 160 for validation and 200 for the final test."""
    X_train_val, X_test, y_train_val, y_test = train_test_split(
        X, y, test_size=0.20, random_state=RANDOM_STATE
    )
    X_train, X_validation, y_train, y_validation = train_test_split(
        X_train_val, y_train_val, test_size=0.1875, random_state=RANDOM_STATE
    )
    return {
        "train": (X_train, y_train),
        "validation": (X_validation, y_validation),
        "train_and_validation": (X_train_val, y_train_val),
        "test": (X_test, y_test),
    }


def file_name(model_name: str) -> str:
    """'Tuned Random Forest' -> 'tuned_random_forest'."""
    return model_name.lower().replace(" ", "_")


def train(
    data_path: str | Path = DEFAULT_DATA,
    artifact_path: str | Path = DEFAULT_ARTIFACT,
    report_path: str | Path = DEFAULT_REPORT,
) -> dict[str, Any]:
    """Select a model on validation data, then evaluate once on held-out test data."""
    artifact_path = Path(artifact_path)
    report_path = Path(report_path)
    artifact_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    data = load_dataset(data_path)
    X, y = data.loc[:, FEATURES], data[TARGET]

    parts = split_rows(X, y)
    X_train, y_train = parts["train"]
    X_validation, y_validation = parts["validation"]
    X_train_val, y_train_val = parts["train_and_validation"]
    X_test, y_test = parts["test"]

    candidates: dict[str, Pipeline] = {
        "Linear Regression": build_pipeline(LinearRegression()),
        "Random Forest": build_pipeline(
            RandomForestRegressor(n_estimators=250, random_state=RANDOM_STATE, n_jobs=-1)
        ),
    }

    search = RandomizedSearchCV(
        estimator=build_pipeline(
            RandomForestRegressor(random_state=RANDOM_STATE, n_jobs=-1)
        ),
        param_distributions={
            "model__n_estimators": [150, 250, 350],
            "model__max_depth": [None, 8, 14, 22],
            "model__min_samples_split": [2, 5, 10],
            "model__min_samples_leaf": [1, 2, 4],
        },
        n_iter=10,
        scoring="neg_mean_absolute_error",
        cv=KFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE),
        random_state=RANDOM_STATE,
        n_jobs=-1,
        refit=True,
    )
    search.fit(X_train, y_train)
    candidates["Tuned Random Forest"] = search.best_estimator_

    validation_scores: dict[str, dict[str, float]] = {}
    for name, model in candidates.items():
        if name != "Tuned Random Forest":
            model.fit(X_train, y_train)
        validation_scores[name] = score_predictions(y_validation, model.predict(X_validation))

    selected_name = min(validation_scores, key=lambda name: validation_scores[name]["mae_minutes"])
    selected_model = candidates[selected_name]

    # Keep every trained model, a table comparing them, and a few example
    # predictions. These use the validation rows, so the test rows stay unseen.
    sample_rows = X_validation.head(SAMPLE_PREDICTION_ROWS)
    samples = sample_rows.copy()
    samples["Actual_Delivery_Time_min"] = y_validation.head(SAMPLE_PREDICTION_ROWS)
    for name, model in candidates.items():
        joblib.dump(model, artifact_path.parent / f"{file_name(name)}.joblib")
        samples[f"{name} prediction"] = model.predict(sample_rows).round(1)
    samples.to_csv(report_path.parent / "sample_predictions.csv", index=False)

    comparison = pd.DataFrame(validation_scores).T.rename_axis("model").sort_values("mae_minutes").round(3)
    comparison["selected"] = comparison.index == selected_name
    comparison.to_csv(report_path.parent / "model_comparison.csv")
    # Keep the untouched test set out of selection and tuning. Refit the chosen
    # pipeline on train+validation data, then score once on the held-out test.
    selected_model.fit(X_train_val, y_train_val)
    test_scores = score_predictions(y_test, selected_model.predict(X_test))

    artifact = {
        "model": selected_model,
        "model_name": selected_name,
        "features": list(FEATURES),
        "target": TARGET,
        "validation_mae_minutes": validation_scores[selected_name]["mae_minutes"],
        "test_metrics": test_scores,
        "training_rows": int(len(X_train_val)),
        "test_rows": int(len(X_test)),
        "random_state": RANDOM_STATE,
    }
    joblib.dump(artifact, artifact_path)

    report = {
        "selected_model": selected_name,
        "selection_metric": "validation_mae_minutes",
        "validation_scores": validation_scores,
        "test_metrics": test_scores,
        "test_size": len(X_test),
        "training_size_including_validation": len(X_train_val),
        "random_state": RANDOM_STATE,
        "best_random_forest_parameters": search.best_params_,
        "notes": "Model selection used validation data. Test metrics were calculated once after selection.",
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA, help="Path to raw delivery CSV")
    parser.add_argument("--model", type=Path, default=DEFAULT_ARTIFACT, help="Output model artifact path")
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT, help="Output metrics JSON path")
    args = parser.parse_args()
    result = train(args.data, args.model, args.report)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

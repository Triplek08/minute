"""Make extra columns from the delivery data and check which inputs matter most.

Run it with:  python -m src.features

It saves three files:
  data/processed/engineered_delivery_data.csv  the data with the extra columns
  reports/feature_relevance.csv                how strongly each column is linked to delivery time
  reports/unusual_delivery_times.csv           orders that took unusually long
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import Pipeline

from src.schema import CATEGORICAL_FEATURES, FEATURES, NUMERIC_FEATURES, TARGET
from src.train import DEFAULT_DATA, ROOT, build_preprocessor, load_dataset, split_rows

ENGINEERED_DATA = ROOT / "data" / "processed" / "engineered_delivery_data.csv"
REPORTS = ROOT / "reports"

# Traffic as a number, so heavier traffic counts for more.
TRAFFIC_SCORES = {"Low": 1, "Medium": 2, "High": 3}
# Weather types with clearly longer average delivery times in the data.
SLOW_WEATHER = ("Rainy", "Foggy", "Snowy")
EXTRA_COLUMNS = ("Traffic_Score", "Slow_Weather", "Distance_x_Traffic", "Distance_x_Slow_Weather")


def add_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of the data with the four extra columns added."""
    result = frame.copy()
    result["Traffic_Score"] = result["Traffic_Level"].map(TRAFFIC_SCORES)
    # 1 for slow weather, 0 for other weather, empty when the weather is not known.
    result["Slow_Weather"] = result["Weather"].isin(SLOW_WEATHER).astype(float).where(result["Weather"].notna())
    # A long trip in heavy traffic or bad weather may lose more time than a short one.
    result["Distance_x_Traffic"] = result["Distance_km"] * result["Traffic_Score"]
    result["Distance_x_Slow_Weather"] = result["Distance_km"] * result["Slow_Weather"]
    return result


def feature_relevance(frame: pd.DataFrame) -> pd.DataFrame:
    """Show how much of the differences in delivery time each column explains on its own."""
    target = frame[TARGET]
    rows = []
    for column in (*NUMERIC_FEATURES, *EXTRA_COLUMNS):
        correlation = frame[column].corr(target)
        rows.append(
            {
                "column": column,
                "kind": "extra" if column in EXTRA_COLUMNS else "original",
                "explains_percent": 100 * correlation**2,
                "detail": f"correlation {correlation:+.2f}",
            }
        )
    total_spread = ((target - target.mean()) ** 2).sum()
    for column in CATEGORICAL_FEATURES:
        groups = frame.dropna(subset=[column]).groupby(column)[TARGET]
        means = groups.mean()
        between_groups = (groups.size() * (means - target.mean()) ** 2).sum()
        rows.append(
            {
                "column": column,
                "kind": "original",
                "explains_percent": 100 * between_groups / total_spread,
                "detail": f"slowest {means.idxmax()} {means.max():.0f} min, fastest {means.idxmin()} {means.min():.0f} min",
            }
        )
    table = pd.DataFrame(rows).sort_values("explains_percent", ascending=False).reset_index(drop=True)
    table["explains_percent"] = table["explains_percent"].round(1)
    return table


def unusual_delivery_times(frame: pd.DataFrame) -> pd.DataFrame:
    """Find delivery times far from the rest, using the usual 1.5 x IQR rule."""
    first_quarter, third_quarter = frame[TARGET].quantile([0.25, 0.75])
    reach = 1.5 * (third_quarter - first_quarter)
    unusual = frame[(frame[TARGET] < first_quarter - reach) | (frame[TARGET] > third_quarter + reach)]
    return unusual.sort_values(TARGET, ascending=False)


def validation_check(frame: pd.DataFrame) -> dict[str, float]:
    """Compare linear regression with and without the extra columns on the validation rows."""
    with_extras = add_features(frame)
    parts = split_rows(with_extras.drop(columns=[TARGET]), with_extras[TARGET])
    X_train, y_train = parts["train"]
    X_validation, y_validation = parts["validation"]

    scores = {}
    for name, numeric_columns in (
        ("Original columns", NUMERIC_FEATURES),
        ("Original and extra columns", NUMERIC_FEATURES + EXTRA_COLUMNS),
    ):
        model = Pipeline(
            steps=[("preprocessor", build_preprocessor(numeric_columns)), ("model", LinearRegression())]
        ).fit(X_train, y_train)
        scores[name] = float(mean_absolute_error(y_validation, model.predict(X_validation)))
    return scores


def main(
    data_path: str | Path = DEFAULT_DATA,
    engineered_path: str | Path = ENGINEERED_DATA,
    reports_folder: str | Path = REPORTS,
) -> dict[str, object]:
    engineered_path, reports_folder = Path(engineered_path), Path(reports_folder)
    engineered_path.parent.mkdir(parents=True, exist_ok=True)
    reports_folder.mkdir(parents=True, exist_ok=True)

    data = load_dataset(data_path)
    engineered = add_features(data)
    relevance = feature_relevance(engineered)
    unusual = unusual_delivery_times(data)
    scores = validation_check(data)

    engineered.to_csv(engineered_path, index=False)
    relevance.to_csv(reports_folder / "feature_relevance.csv", index=False)
    unusual.to_csv(reports_folder / "unusual_delivery_times.csv", index=False)

    print("How much of the differences in delivery time each column explains on its own:")
    print(relevance.to_string(index=False))
    print(f"\nUnusually long or short delivery times: {len(unusual)} of {len(data)} orders")
    print("\nAverage error of linear regression on the validation rows (minutes):")
    for name, score in scores.items():
        print(f"  {name}: {score:.2f}")
    return {"relevance": relevance, "unusual": unusual, "validation_mae": scores}


if __name__ == "__main__":
    main()

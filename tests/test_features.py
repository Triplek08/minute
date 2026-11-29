import pandas as pd
import pytest

from src.features import EXTRA_COLUMNS, add_features, feature_relevance, main, unusual_delivery_times, validation_check
from src.schema import FEATURES, TARGET
from src.train import DEFAULT_DATA, load_dataset


@pytest.fixture(scope="module")
def data():
    return load_dataset(DEFAULT_DATA)


def test_extra_columns_are_worked_out_from_the_original_ones():
    orders = pd.DataFrame(
        {
            "Distance_km": [2.0, 10.0, 5.0],
            "Traffic_Level": ["Low", "High", None],
            "Weather": ["Clear", "Snowy", None],
        }
    )
    result = add_features(orders)
    assert list(result["Traffic_Score"][:2]) == [1, 3]
    assert list(result["Slow_Weather"][:2]) == [0, 1]
    assert list(result["Distance_x_Traffic"][:2]) == [2.0, 30.0]
    assert list(result["Distance_x_Slow_Weather"][:2]) == [0.0, 10.0]
    # Unknown traffic or weather stays unknown instead of being guessed.
    assert result.loc[2, list(EXTRA_COLUMNS)].isna().all()
    assert "Traffic_Score" not in orders.columns


def test_distance_explains_the_most(data):
    table = feature_relevance(add_features(data))
    assert set(table["column"]) == set(FEATURES) | set(EXTRA_COLUMNS)
    assert table.iloc[0]["column"] == "Distance_km"
    assert table["explains_percent"].between(0, 100).all()
    assert table["explains_percent"].is_monotonic_decreasing


def test_unusual_delivery_times_are_far_above_the_rest(data):
    unusual = unusual_delivery_times(data)
    assert 0 < len(unusual) < 20
    assert unusual[TARGET].min() > data[TARGET].quantile(0.75)


def test_extra_columns_are_checked_on_validation_rows(data):
    scores = validation_check(data)
    assert set(scores) == {"Original columns", "Original and extra columns"}
    assert all(3 < score < 12 for score in scores.values())


def test_running_the_script_saves_its_files(tmp_path):
    main(engineered_path=tmp_path / "engineered.csv", reports_folder=tmp_path / "reports")
    engineered = pd.read_csv(tmp_path / "engineered.csv")
    assert len(engineered) == 1000
    assert set(EXTRA_COLUMNS) <= set(engineered.columns)
    assert (tmp_path / "reports" / "feature_relevance.csv").exists()
    assert (tmp_path / "reports" / "unusual_delivery_times.csv").exists()

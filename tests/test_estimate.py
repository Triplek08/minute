import math

import pandas as pd
import pytest
from sklearn.linear_model import LinearRegression

from src.estimate import (
    COURIERS,
    DEFAULT_REQUEST,
    HANDOFF_BUFFER_MIN,
    KM_PER_MILE,
    PREP_TIERS,
    WEATHER,
    WINDOWS,
    answer,
    model_inputs,
)
from src.geo import AddressNotFound, LookupUnavailable
from src.schema import DISTANCE_RANGE_KM, FEATURES, TARGET
from src.train import DEFAULT_DATA, build_pipeline, load_dataset


@pytest.fixture(scope="module")
def artifact():
    data = load_dataset(DEFAULT_DATA)
    model = build_pipeline(LinearRegression()).fit(data.loc[:, FEATURES], data[TARGET])
    return {"model": model, "model_name": "Linear Regression", "test_metrics": {"mae_minutes": 6.2}}


def ask(artifact, **changes):
    return answer(artifact, {**DEFAULT_REQUEST, **changes})


def test_opening_route_gets_an_estimate_with_a_window_around_it(artifact):
    result = ask(artifact)
    assert result["ok"] is True
    assert result["id"] == DEFAULT_REQUEST["id"]
    assert result["miles"] == 2.1
    assert result["lower"] == result["estimate"] - 6
    assert result["upper"] == result["estimate"] + 6


def test_breakdown_adds_up_to_the_window(artifact):
    for size in PREP_TIERS:
        result = ask(artifact, size=size, miles=4.0)
        assert (result["prep_min"], result["prep_max"]) == PREP_TIERS[size]
        assert result["prep_min"] + result["transit_min"] + HANDOFF_BUFFER_MIN == result["lower"]
        assert result["prep_max"] + result["transit_max"] + HANDOFF_BUFFER_MIN == result["upper"]


def test_longer_trips_and_bigger_orders_take_longer(artifact):
    assert ask(artifact, miles=6.0)["estimate"] > ask(artifact, miles=1.0)["estimate"]
    assert ask(artifact, size="large")["estimate"] > ask(artifact, size="small")["estimate"]


@pytest.mark.parametrize(
    ("group", "default", "other"),
    [("courier", "bike", "car"), ("window", "peak", "offpeak"), ("weather", "clear", "rain")],
)
def test_chip_change_matches_what_switching_the_chip_does(artifact, group, default, other):
    before = ask(artifact, **{group: default})
    after = ask(artifact, **{group: other})
    assert after["estimate"] - before["estimate"] == before["deltas"][group] == after["deltas"][group]


def test_screen_choices_use_categories_that_exist_in_the_data():
    data = pd.read_csv(DEFAULT_DATA)
    assert set(WEATHER.values()) <= set(data["Weather"].dropna())
    assert set(COURIERS.values()) <= set(data["Vehicle_Type"].dropna())
    for window in WINDOWS.values():
        assert window["Time_of_Day"] in set(data["Time_of_Day"].dropna())
        assert window["Traffic_Level"] in set(data["Traffic_Level"].dropna())
    for low, high in PREP_TIERS.values():
        assert data["Preparation_Time_min"].min() <= low <= high <= data["Preparation_Time_min"].max()


def test_model_inputs_cover_every_feature_and_leave_experience_empty():
    row = model_inputs(3.0, "medium", {"courier": "car", "window": "offpeak", "weather": "rain"})
    assert set(row) == set(FEATURES)
    assert row["Preparation_Time_min"] == 13.5
    assert math.isnan(row["Courier_Experience_yrs"])
    assert (row["Vehicle_Type"], row["Time_of_Day"], row["Traffic_Level"], row["Weather"]) == (
        "Car",
        "Afternoon",
        "Low",
        "Rainy",
    )


def test_distance_range_matches_the_dataset():
    distances = pd.read_csv(DEFAULT_DATA)["Distance_km"]
    assert DISTANCE_RANGE_KM == (distances.min(), distances.max())


def test_trips_longer_than_the_data_are_refused(artifact):
    limit_miles = DISTANCE_RANGE_KM[1] / KM_PER_MILE
    assert ask(artifact, miles=limit_miles - 0.05)["ok"] is True
    result = ask(artifact, miles=limit_miles + 0.5)
    assert result == {"id": 0, "ok": False, "message": "Over 12.4 mi limit"}


def test_very_short_trips_use_the_shortest_distance_in_the_data(artifact):
    shortest_miles = DISTANCE_RANGE_KM[0] / KM_PER_MILE
    tiny = ask(artifact, miles=0.1)
    assert tiny["ok"] is True
    assert tiny["miles"] == 0.1
    assert tiny["estimate"] == ask(artifact, miles=shortest_miles)["estimate"]


def test_typed_addresses_are_looked_up(artifact):
    seen = []

    def lookup(pickup, dropoff):
        seen.append((pickup, dropoff))
        return 5.0

    result = answer(
        artifact,
        {**DEFAULT_REQUEST, "id": 7, "pickup": "  1 Main  St ", "dropoff": "9 High St", "miles": None},
        find_distance_km=lookup,
    )
    assert seen == [("1 Main St", "9 High St")]
    assert result["ok"] is True
    assert result["id"] == 7
    assert result["miles"] == round(5.0 / KM_PER_MILE, 1)
    assert result["estimate"] == ask(artifact, miles=5.0 / KM_PER_MILE)["estimate"]


@pytest.mark.parametrize(
    ("error", "message"),
    [(AddressNotFound("x"), "Address not found"), (LookupUnavailable("x"), "Lookup unavailable")],
)
def test_lookup_problems_become_short_messages(artifact, error, message):
    def lookup(pickup, dropoff):
        raise error

    result = answer(artifact, {**DEFAULT_REQUEST, "miles": None}, find_distance_km=lookup)
    assert result == {"id": 0, "ok": False, "message": message}


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"pickup": ""}, "Enter addresses"),
        ({"dropoff": None}, "Enter addresses"),
        ({"miles": "far"}, "Enter addresses"),
        ({"miles": -1}, "Enter addresses"),
        ({"miles": True}, "Enter addresses"),
        ({"miles": float("nan")}, "Enter addresses"),
        ({"size": "huge"}, "Choice not recognised"),
        ({"weather": "snow"}, "Choice not recognised"),
    ],
)
def test_bad_requests_are_refused(artifact, changes, message):
    result = ask(artifact, **changes)
    assert result["ok"] is False
    assert result["message"] == message


def test_requests_that_are_not_objects_are_refused(artifact):
    assert answer(artifact, "estimate please") == {"id": None, "ok": False, "message": "Enter addresses"}

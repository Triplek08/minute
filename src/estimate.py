"""Turn the choices made on the Minute screens into a model estimate.

The screens send a small request: a route, an order size, and the courier,
time-of-day and weather choices. This module changes that request into the
seven columns the model was trained on, asks the model for the delivery time,
and sends back the numbers the screens show.
"""

from __future__ import annotations

import math
from typing import Any, Callable

from src.geo import AddressNotFound, LookupUnavailable, route_distance_km
from src.predict import predict_many
from src.schema import DISTANCE_RANGE_KM

KM_PER_MILE = 1.609344
MIN_DISTANCE_KM, MAX_DISTANCE_KM = DISTANCE_RANGE_KM
# The design sets aside a fixed three minutes for handing the order over at the door.
HANDOFF_BUFFER_MIN = 3
MAX_ADDRESS_LENGTH = 200

# Order size on the screen -> kitchen preparation minutes (low, high).
PREP_TIERS = {"small": (8, 10), "medium": (12, 15), "large": (18, 22)}
# Each group of chips has two choices. The first one is the default.
COURIERS = {"bike": "Bike", "car": "Car"}
WINDOWS = {
    "peak": {"Time_of_Day": "Evening", "Traffic_Level": "High"},
    "offpeak": {"Time_of_Day": "Afternoon", "Traffic_Level": "Low"},
}
WEATHER = {"clear": "Clear", "rain": "Rainy"}
CONDITION_GROUPS = {"courier": COURIERS, "window": WINDOWS, "weather": WEATHER}

# The route and choices the Estimator screen opens with.
DEFAULT_REQUEST = {
    "id": 0,
    "pickup": "742 Valencia St, Mission",
    "dropoff": "415 Howard St, SoMa",
    "miles": 2.1,
    "size": "medium",
    "courier": "bike",
    "window": "peak",
    "weather": "clear",
}


def model_inputs(distance_km: float, size: str, conditions: dict[str, str]) -> dict[str, Any]:
    """Build one row of model inputs from the choices on the screens."""
    prep_low, prep_high = PREP_TIERS[size]
    return {
        "Distance_km": distance_km,
        "Preparation_Time_min": (prep_low + prep_high) / 2,
        # The screens do not ask about the courier's experience. Leaving it empty
        # lets the model fill in the usual value, as it does for missing data.
        "Courier_Experience_yrs": math.nan,
        "Weather": WEATHER[conditions["weather"]],
        "Vehicle_Type": COURIERS[conditions["courier"]],
        **WINDOWS[conditions["window"]],
    }


def _clean_address(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    return " ".join(value.split())[:MAX_ADDRESS_LENGTH]


def answer(
    artifact: dict[str, Any],
    request: Any,
    find_distance_km: Callable[[str, str], float] = route_distance_km,
) -> dict[str, Any]:
    """Answer one request from the screens with the model's estimate."""
    request_id = request.get("id") if isinstance(request, dict) else None

    def problem(message: str) -> dict[str, Any]:
        return {"id": request_id, "ok": False, "message": message}

    if not isinstance(request, dict):
        return problem("Enter addresses")

    size = request.get("size")
    conditions = {group: request.get(group) for group in CONDITION_GROUPS}
    if size not in PREP_TIERS or any(conditions[group] not in options for group, options in CONDITION_GROUPS.items()):
        return problem("Choice not recognised")

    pickup = _clean_address(request.get("pickup"))
    dropoff = _clean_address(request.get("dropoff"))
    if not pickup or not dropoff:
        return problem("Enter addresses")

    miles = request.get("miles")
    if miles is None:
        try:
            distance_km = find_distance_km(pickup, dropoff)
        except AddressNotFound:
            return problem("Address not found")
        except LookupUnavailable:
            return problem("Lookup unavailable")
    elif isinstance(miles, bool) or not isinstance(miles, (int, float)) or not math.isfinite(miles) or miles <= 0:
        return problem("Enter addresses")
    else:
        distance_km = miles * KM_PER_MILE

    if distance_km > MAX_DISTANCE_KM:
        return problem(f"Over {MAX_DISTANCE_KM / KM_PER_MILE:.1f} mi limit")
    # Very short trips use the shortest distance the model has seen.
    model_km = max(distance_km, MIN_DISTANCE_KM)

    # One row for the current choices, then two rows per chip group so the
    # screens can show what switching each choice changes.
    rows = [model_inputs(model_km, size, conditions)]
    for group, options in CONDITION_GROUPS.items():
        for option in options:
            rows.append(model_inputs(model_km, size, {**conditions, group: option}))
    minutes = [round(value) for value in predict_many(artifact, rows)]

    estimate = minutes[0]
    deltas = {
        group: minutes[2 + 2 * index] - minutes[1 + 2 * index]
        for index, group in enumerate(CONDITION_GROUPS)
    }

    # The window is the estimate plus or minus the model's average test error.
    typical_error = round(float(artifact["test_metrics"]["mae_minutes"]))
    lower = max(1, estimate - typical_error)
    upper = estimate + typical_error

    # The model predicts the whole delivery. The breakdown shows the kitchen time
    # for the order size, the fixed handoff time, and what is left for the trip.
    prep_low, prep_high = PREP_TIERS[size]
    transit_low = max(1, lower - prep_low - HANDOFF_BUFFER_MIN)
    transit_high = max(transit_low, upper - prep_high - HANDOFF_BUFFER_MIN)

    return {
        "id": request_id,
        "ok": True,
        "pickup": pickup,
        "dropoff": dropoff,
        "miles": round(distance_km / KM_PER_MILE, 1),
        "estimate": estimate,
        "lower": lower,
        "upper": upper,
        "prep_min": prep_low,
        "prep_max": prep_high,
        "transit_min": transit_low,
        "transit_max": transit_high,
        "buffer": HANDOFF_BUFFER_MIN,
        "deltas": deltas,
        "typical_error": typical_error,
        "model_name": artifact.get("model_name", ""),
    }

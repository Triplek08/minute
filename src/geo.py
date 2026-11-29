"""Find the road distance between two typed addresses.

Two free OpenStreetMap services are used. Nominatim turns each address into a
map position, and OSRM measures the driving route between the two positions.
Sample routes on the Estimator screen already carry a distance, so they never
reach this code.
"""

from __future__ import annotations

import json
import math
import threading
import time
from functools import lru_cache
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OSRM_URL = "https://router.project-osrm.org/route/v1/driving"
# Nominatim asks every app to name itself and to send at most one request a second.
USER_AGENT = "minute-delivery-estimator/1.0"
SECONDS_BETWEEN_SEARCHES = 1.0
TIMEOUT_SECONDS = 8
# Roads are longer than a straight line. This is only used if OSRM cannot be reached.
ROAD_DETOUR_FACTOR = 1.3
EARTH_RADIUS_KM = 6371.0088

Position = tuple[float, float]  # (latitude, longitude)

_search_lock = threading.Lock()
_last_search = 0.0


class AddressNotFound(LookupError):
    """The map service does not know this address."""


class LookupUnavailable(RuntimeError):
    """The map service could not be reached or sent an unusable reply."""


def _get_json(url: str) -> Any:
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept-Language": "en"})
    try:
        with urlopen(request, timeout=TIMEOUT_SECONDS) as reply:  # noqa: S310 - fixed https URLs
            return json.load(reply)
    except (OSError, ValueError) as error:
        raise LookupUnavailable(str(error)) from error


def _wait_for_search_slot() -> None:
    global _last_search
    with _search_lock:
        wait = SECONDS_BETWEEN_SEARCHES - (time.monotonic() - _last_search)
        if wait > 0:
            time.sleep(wait)
        _last_search = time.monotonic()


@lru_cache(maxsize=512)
def _find_position(address: str, near: Position | None) -> Position:
    query = {"q": address, "format": "jsonv2", "limit": 1}
    if near is not None:
        # Prefer matches around the pickup point, so "12 Main St" stays in the same town.
        latitude, longitude = near
        query["viewbox"] = f"{longitude - 0.5},{latitude + 0.5},{longitude + 0.5},{latitude - 0.5}"
    _wait_for_search_slot()
    matches = _get_json(f"{NOMINATIM_URL}?{urlencode(query)}")
    if not isinstance(matches, list):
        raise LookupUnavailable("The address search sent an unexpected reply.")
    if not matches:
        raise AddressNotFound(address)
    try:
        return float(matches[0]["lat"]), float(matches[0]["lon"])
    except (KeyError, TypeError, ValueError) as error:
        raise LookupUnavailable("The address search sent an unexpected reply.") from error


def find_position(address: str, near: Position | None = None) -> Position:
    """Return (latitude, longitude) for an address."""
    cleaned = " ".join(address.split())
    if not cleaned:
        raise AddressNotFound(address)
    if near is not None:
        near = (round(near[0], 1), round(near[1], 1))
    return _find_position(cleaned.lower(), near)


def straight_line_km(start: Position, end: Position) -> float:
    """Distance along the earth's surface between two positions."""
    lat1, lon1, lat2, lon2 = map(math.radians, (*start, *end))
    a = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(a))


def road_km(start: Position, end: Position) -> float:
    """Driving distance between two positions."""
    url = f"{OSRM_URL}/{start[1]:.6f},{start[0]:.6f};{end[1]:.6f},{end[0]:.6f}?overview=false"
    try:
        reply = _get_json(url)
        return float(reply["routes"][0]["distance"]) / 1000
    except (LookupUnavailable, KeyError, IndexError, TypeError, ValueError):
        return straight_line_km(start, end) * ROAD_DETOUR_FACTOR


def route_distance_km(pickup: str, dropoff: str) -> float:
    """Driving distance in kilometres between two typed addresses."""
    start = find_position(pickup)
    end = find_position(dropoff, near=start)
    return road_km(start, end)

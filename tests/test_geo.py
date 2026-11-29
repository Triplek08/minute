from urllib.parse import parse_qs, urlparse

import pytest

from src import geo


@pytest.fixture(autouse=True)
def no_waiting_and_no_cache(monkeypatch):
    monkeypatch.setattr(geo, "SECONDS_BETWEEN_SEARCHES", 0)
    geo._find_position.cache_clear()
    yield
    geo._find_position.cache_clear()


def fake_map(monkeypatch, places, route_metres=None):
    """Answer address searches from `places` and route requests with `route_metres`."""
    calls = []

    def reply(url):
        calls.append(url)
        if url.startswith(geo.NOMINATIM_URL):
            address = parse_qs(urlparse(url).query)["q"][0]
            position = places.get(address)
            return [] if position is None else [{"lat": str(position[0]), "lon": str(position[1])}]
        if route_metres is None:
            raise geo.LookupUnavailable("route service is down")
        return {"code": "Ok", "routes": [{"distance": route_metres}]}

    monkeypatch.setattr(geo, "_get_json", reply)
    return calls


def test_straight_line_distance_of_one_degree_of_latitude():
    assert geo.straight_line_km((0.0, 0.0), (1.0, 0.0)) == pytest.approx(111.19, abs=0.05)
    assert geo.straight_line_km((6.5, 3.4), (6.5, 3.4)) == 0


def test_address_is_found_once_and_then_remembered(monkeypatch):
    calls = fake_map(monkeypatch, {"12 market road": (6.5, 3.4)})
    assert geo.find_position("12  Market Road") == (6.5, 3.4)
    assert geo.find_position("12 market road") == (6.5, 3.4)
    assert len(calls) == 1


def test_unknown_or_empty_address_is_reported(monkeypatch):
    fake_map(monkeypatch, {})
    with pytest.raises(geo.AddressNotFound):
        geo.find_position("nowhere at all")
    with pytest.raises(geo.AddressNotFound):
        geo.find_position("   ")


def test_unexpected_search_reply_is_reported(monkeypatch):
    monkeypatch.setattr(geo, "_get_json", lambda url: {"error": "busy"})
    with pytest.raises(geo.LookupUnavailable):
        geo.find_position("12 market road")


def test_route_distance_uses_the_road_route(monkeypatch):
    calls = fake_map(monkeypatch, {"a street": (6.50, 3.40), "b street": (6.52, 3.40)}, route_metres=4200)
    assert geo.route_distance_km("A Street", "B Street") == pytest.approx(4.2)
    # The drop-off search is told to prefer places near the pickup point.
    assert "viewbox" not in parse_qs(urlparse(calls[0]).query)
    assert "viewbox" in parse_qs(urlparse(calls[1]).query)
    assert calls[2].startswith(f"{geo.OSRM_URL}/3.400000,6.500000;3.400000,6.520000")


def test_route_distance_falls_back_to_a_straight_line_estimate(monkeypatch):
    fake_map(monkeypatch, {"a street": (6.50, 3.40), "b street": (6.52, 3.40)}, route_metres=None)
    straight = geo.straight_line_km((6.50, 3.40), (6.52, 3.40))
    assert geo.route_distance_km("a street", "b street") == pytest.approx(straight * geo.ROAD_DETOUR_FACTOR)


def test_network_failure_is_reported(monkeypatch):
    def offline(request, timeout):
        raise OSError("no network")

    monkeypatch.setattr(geo, "urlopen", offline)
    with pytest.raises(geo.LookupUnavailable):
        geo.find_position("12 market road")

import json
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def screens_response(app) -> dict:
    """The answer the app handed to the Minute screens."""
    screens = [element for element in app.main if element.type == "component_instance"]
    assert len(screens) == 1
    assert screens[0].proto.component_name.endswith("minute_screens")
    return json.loads(screens[0].proto.json_args)["response"]


def test_app_opens_with_a_model_estimate_for_the_first_route():
    # CI trains before pytest. On a fresh checkout the app trains the model itself.
    app = AppTest.from_file(str(APP_PATH), default_timeout=180).run()
    assert not app.exception

    response = screens_response(app)
    assert response["ok"] is True
    assert response["id"] == 0
    assert response["miles"] == 2.1
    assert response["lower"] < response["estimate"] < response["upper"]


def test_app_answers_a_request_from_the_screens():
    app = AppTest.from_file(str(APP_PATH), default_timeout=180)
    app.session_state["minute_screens"] = {
        "id": 3,
        "pickup": "188 Bedford Ave, Williamsburg",
        "dropoff": "92 Crosby St, SoHo",
        "miles": 3.4,
        "size": "large",
        "courier": "car",
        "window": "offpeak",
        "weather": "rain",
    }
    app.run()
    assert not app.exception

    response = screens_response(app)
    assert response["ok"] is True
    assert response["id"] == 3
    assert response["miles"] == 3.4
    assert (response["prep_min"], response["prep_max"]) == (18, 22)

from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_streamlit_app_renders_without_an_uncaught_exception():
    app_path = Path(__file__).resolve().parents[1] / "app.py"
    app = AppTest.from_file(str(app_path)).run()
    assert not app.exception
    assert any("How long until it gets here?" in title.value for title in app.title)

    # CI trains before pytest; the conditional also keeps this smoke test useful
    # for a fresh checkout before the developer has generated a local artifact.
    model_path = app_path.parent / "models" / "delivery_time_model.joblib"
    if model_path.exists():
        app.button[0].click().run()
        assert not app.exception
        assert any("Estimated delivery time" in item.value for item in app.markdown)


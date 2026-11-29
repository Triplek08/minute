"""The Minute app.

Streamlit shows the supplied Minute screens (the files in frontend/) and
answers every estimate they ask for with the trained model.

Run it with:  streamlit run app.py
"""

import mimetypes
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from src.estimate import DEFAULT_REQUEST, answer
from src.predict import load_artifact
from src.train import train

# Some Windows computers report the wrong file type for .js and .html files.
# A browser will not load the screens then, so the right types are set here.
mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/html", ".html")

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "models" / "delivery_time_model.joblib"
SCREENS_KEY = "minute_screens"

st.set_page_config(page_title="Minute — Food Delivery Time Estimator", page_icon="◷", layout="wide")

# The screens fill the whole page, so Streamlit's own header, padding and
# loading fade are switched off.
st.html(
    """
    <style>
    header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
    [data-testid="stStatusWidget"], footer { display: none !important; }
    .stApp, [data-testid="stAppViewContainer"] { background: #FFFFFF; }
    [data-testid="stMainBlockContainer"] { padding: 0 !important; max-width: none !important; }
    [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] { gap: 0 !important; }
    [data-testid="stElementContainer"] { opacity: 1 !important; transition: none !important; }
    [data-testid="stElementContainer"]:has(> [data-testid="stHtml"]) { display: none !important; }
    iframe[title$="minute_screens"] { display: block; }
    </style>
    """
)

# The three screens live in frontend/. Streamlit serves that folder as a component.
minute_screens = components.declare_component("minute_screens", path=str(ROOT / "frontend"))


@st.cache_resource(show_spinner=False)
def read_model(path: Path, last_changed: float):
    """Load the saved model once and reuse it until the file changes."""
    return load_artifact(path)


def get_model():
    if not MODEL_PATH.is_file():
        with st.spinner("Training the model for the first run. This can take up to a minute."):
            train(artifact_path=MODEL_PATH)
    return read_model(MODEL_PATH, MODEL_PATH.stat().st_mtime)


try:
    artifact = get_model()
except (OSError, ValueError) as error:
    st.error(f"The trained model is not available: {error}")
    st.code("python -m src.train\nstreamlit run app.py", language="bash")
    st.stop()

# The screens send a request each time someone asks for an estimate. Until the
# first one arrives, the route the Estimator screen opens with is answered.
request = st.session_state.get(SCREENS_KEY) or DEFAULT_REQUEST
minute_screens(response=answer(artifact, request), key=SCREENS_KEY, default=None)

"""The page where users enter an order and get a delivery-time estimate."""

from pathlib import Path

import streamlit as st

from src.predict import load_artifact, predict_minutes

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "models" / "delivery_time_model.joblib"

st.set_page_config(page_title="Minute — Delivery estimator", page_icon="◷", layout="wide")
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Alata&family=Instrument+Sans:wght@400;500;600;700&family=Source+Code+Pro:wght@500;600&display=swap');
    html, body, [class*="css"] { font-family: 'Instrument Sans', sans-serif; }
    h1, h2, h3 { font-family: 'Alata', sans-serif; letter-spacing: -0.03em; }
    .block-container { max-width: 1120px; padding-top: 2rem; }
    .minute-brand { font-family: 'Alata', sans-serif; font-size: 1.25rem; font-weight: 600; }
    .minute-kicker { color: #626262; text-transform: uppercase; letter-spacing: .12em; font-size: .72rem; }
    .minute-result { border: 1px solid #dedede; border-radius: 20px; padding: 2rem; background: #fafafa; }
    .minute-number { font-family: 'Source Code Pro', monospace; font-size: clamp(3rem, 8vw, 5rem); line-height: 1; letter-spacing: -.07em; color: #111; }
    .minute-card { background: #f6f6f5; border-radius: 14px; padding: 1.1rem; min-height: 130px; }
    div[data-testid="stForm"] { border: 1px solid #dedede; border-radius: 20px; padding: 1.4rem; }
    div.stButton > button, div[data-testid="stFormSubmitButton"] > button { border-radius: 999px; min-height: 3rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

header, nav = st.columns([1, 2])
with header:
    st.markdown("<div class='minute-brand'>◷ &nbsp; Minute</div>", unsafe_allow_html=True)
with nav:
    st.caption("DELIVERY TIME ESTIMATOR")

st.divider()
st.markdown("<div class='minute-kicker'>An estimate, with the minutes explained</div>", unsafe_allow_html=True)
st.title("How long until it gets here?")
st.write("Enter the trip and order conditions to estimate delivery time from historical delivery data.")

try:
    artifact = load_artifact(MODEL_PATH)
except (OSError, ValueError) as error:
    st.error(f"The trained model is not available: {error}")
    st.code("python -m src.train\nstreamlit run app.py", language="bash")
    st.stop()

left, right = st.columns([1.15, 0.85], gap="large")
with left:
    st.subheader("Order and route")
    with st.form("estimate_form"):
        c1, c2 = st.columns(2)
        distance = c1.number_input("Distance (km)", min_value=0.59, max_value=19.99, value=5.0, step=0.1)
        prep = c2.number_input("Preparation time (min)", min_value=5, max_value=29, value=15, step=1)
        c3, c4 = st.columns(2)
        weather = c3.selectbox("Weather", ["Clear", "Windy", "Rainy", "Foggy", "Snowy"])
        traffic = c4.selectbox("Traffic", ["Low", "Medium", "High"], index=1)
        c5, c6 = st.columns(2)
        time_of_day = c5.selectbox("Time of day", ["Morning", "Afternoon", "Evening", "Night"])
        vehicle = c6.selectbox("Courier vehicle", ["Bike", "Scooter", "Car"])
        experience = st.slider("Courier experience (years)", min_value=0, max_value=9, value=3)
        submitted = st.form_submit_button("Estimate delivery time", type="primary", use_container_width=True)

with right:
    st.subheader("Your estimate")
    if submitted:
        inputs = {
            "Distance_km": distance,
            "Preparation_Time_min": prep,
            "Courier_Experience_yrs": experience,
            "Weather": weather,
            "Traffic_Level": traffic,
            "Time_of_Day": time_of_day,
            "Vehicle_Type": vehicle,
        }
        estimate = predict_minutes(artifact, inputs)
        st.markdown(
            f"<div class='minute-result'><div class='minute-kicker'>Estimated delivery time</div><div class='minute-number'>{estimate:.0f}<span style='font-size:1.5rem;letter-spacing:0'> min</span></div><p style='margin-bottom:0;color:#626262'>A model estimate based on similar records in the supplied dataset.</p></div>",
            unsafe_allow_html=True,
        )
        st.caption(
            f"Held-out test MAE: {artifact['test_metrics']['mae_minutes']:.1f} minutes. "
            "This is an average error, not a guaranteed arrival window."
        )
    else:
        st.info("Add the order conditions and submit to see an estimate.")
        st.caption("No address lookup is used. Enter route distance directly.")

st.divider()
st.subheader("What shapes the estimate")
cols = st.columns(3)
for col, icon, title, body in zip(
    cols,
    ("↗", "☁", "⌂"),
    ("Street distance", "City conditions", "Kitchen preparation"),
    (
        "Longer trips generally take more time. Distance is entered directly in kilometres.",
        "Weather, traffic, time of day, and vehicle type describe the conditions in the training records.",
        "Preparation time is supplied as an input because the dataset does not contain item counts or order sizes.",
    ),
):
    with col:
        st.markdown(
            f"<div class='minute-card'><div style='font-size:1.4rem'>{icon}</div><strong>{title}</strong><p style='color:#626262;margin-bottom:0'>{body}</p></div>",
            unsafe_allow_html=True,
        )

with st.expander("About this model"):
    st.write(
        f"The selected model is **{artifact['model_name']}**. It was selected using a validation split, "
        "then evaluated on a separate held-out test split. The model pipeline includes missing-value "
        "imputation and categorical encoding so the app uses the same transformations as training. "
        "See the README and docs for methodology, limitations, and reproducible commands."
    )

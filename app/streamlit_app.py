"""Web application: predict the incident profile of a new neighbourhood.

Run from the repository root:
    streamlit run app/streamlit_app.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd
import streamlit as st

from predict import load_model, plot_case, predict

st.set_page_config(page_title="Incident profile of a neighbourhood", page_icon="🚨")
st.title("Incident profile of a neighbourhood")
st.caption(
    "Correspondence analysis (AFC) on SIMULATED data for 12 neighbourhoods of Yaounde. "
    "Enter the incidents of a new neighbourhood to see where it falls on the map."
)


@st.cache_resource
def get_model():
    return load_model()


try:
    model = get_model()
except FileNotFoundError as err:
    st.error(str(err))
    st.stop()

defaults = [int(round(v * 100)) for v in model["c"]]  # start from the average profile

with st.form("new_neighbourhood"):
    st.subheader("Number of incidents (or percentages) per type")
    left, right = st.columns(2)
    counts = {}
    for i, name in enumerate(model["col_names"]):
        counts[name] = (left if i % 2 == 0 else right).number_input(
            name, min_value=0, value=defaults[i], step=1
        )
    submitted = st.form_submit_button("Predict")

if submitted:
    try:
        result = predict(counts, model)
    except ValueError as err:  # bad input: clear message, no crash
        st.error(str(err))
        st.stop()

    st.success(f"Prediction: {result['prediction']}")
    st.write(result["explanation"])
    for message in result["warnings"]:
        st.warning(message)

    st.subheader("Position on the factorial map")
    st.pyplot(plot_case(result, model))
    st.write(
        "Coordinates (axes 1-3): "
        + ", ".join(f"{v:.3f}" for v in result["coordinates"][:3])
        + f"  |  quality on axes 1-2: {result['quality_axes_1_2']:.2f}"
    )

    st.subheader("Why? Standardised residuals")
    st.caption("Above +1.96: over-represented. Below -1.96: under-represented.")
    st.dataframe(
        pd.Series(result["std_residuals"], name="Standardised residual").to_frame()
    )

    st.subheader("Closest known neighbourhoods")
    st.dataframe(pd.DataFrame(result["nearest_neighbourhoods"]))

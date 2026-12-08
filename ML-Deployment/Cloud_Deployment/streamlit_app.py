from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

FEATURE_COLUMNS = [
    "age_years",
    "km_driven",
    "engine_cc",
    "owner_count",
    "brand_tier",
]
MODEL_PATH = Path(__file__).resolve().parent / "models" / "bike_price_v1.joblib"


@st.cache_resource
def load_model():
    """Load and cache the trained bike price model once."""
    return joblib.load(MODEL_PATH)


st.set_page_config(page_title="Used Bike Price Predictor", page_icon="🏍️")
st.title("Sabarmati Wheels — Used Two-Wheeler Price Predictor")
st.write("Enter the bike listing details below to estimate the resale price in INR.")

model = load_model()

age_years = st.number_input("Age (years)", min_value=0, max_value=30, value=4, step=1)
km_driven = st.number_input("Kilometers Driven", min_value=0, max_value=500000, value=32000, step=1000)
engine_cc = st.selectbox("Engine CC", options=[100, 110, 125, 150, 160, 200, 350], index=3)
owner_count = st.selectbox("Owner Count", options=[1, 2, 3], index=0)
brand_tier = st.selectbox("Brand Tier (1=Economy, 2=Standard, 3=Premium)", options=[1, 2, 3], index=1)

if st.button("Predict Price", type="primary"):
    input_df = pd.DataFrame(
        [[age_years, km_driven, engine_cc, owner_count, brand_tier]],
        columns=FEATURE_COLUMNS,
    )
    predicted_price = int(round(float(model.predict(input_df)[0])))
    st.metric(label="Estimated Price (INR)", value=f"₹{predicted_price:,}")

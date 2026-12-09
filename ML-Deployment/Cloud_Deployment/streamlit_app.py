import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Bike Price Predictor")
st.title("Bike Price Predictor")

COLS = ["age_years", "km_driven", "engine_cc", "owner_count", "brand_tier"]


@st.cache_resource
def load_model():
    return joblib.load("models/bike_price_v1.joblib")


model = load_model()

age_years = st.number_input("Age (years)", min_value=0.0, max_value=30.0, value=4.0, step=1.0)
km_driven = st.number_input("KM Driven", min_value=0.0, max_value=500000.0, value=32000.0, step=1000.0)
engine_cc = st.number_input("Engine CC", min_value=70.0, max_value=500.0, value=150.0, step=5.0)
owner_count = st.number_input("Owner Count", min_value=1, max_value=5, value=1, step=1)
brand_tier = st.number_input("Brand Tier (1-3)", min_value=1, max_value=3, value=2, step=1)

if st.button("Predict Price"):
    row = pd.DataFrame(
        [[age_years, km_driven, engine_cc, owner_count, brand_tier]],
        columns=COLS,
    )
    pred = round(float(model.predict(row)[0]))
    st.metric(label="Estimated Price (INR)", value=f"₹{pred:,}")
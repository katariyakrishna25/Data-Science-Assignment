import os

import requests
import streamlit as st

from scoring import score_application

st.set_page_config(page_title="Loan Risk Scorer", page_icon="🏦")
st.title("Aarav FinServe NBFC — Loan Risk Scorer")

api_url = os.environ.get("API_URL", "").strip()
mode_label = f"API Mode (`{api_url}`)" if api_url else "Direct Local Scoring Mode"
st.caption(f"Running in: {mode_label}")


def get_score(payload: dict) -> dict:
    """Score via FastAPI when API_URL is set, otherwise call score_application directly."""
    if api_url:
        endpoint = f"{api_url.rstrip('/')}/score"
        resp = requests.post(endpoint, json=payload, timeout=10)
        resp.raise_for_status()
        return resp.json()
    return score_application(payload)


with st.form("loan_application_form"):
    monthly_income_inr = st.number_input(
        "Monthly Income (INR)", min_value=5000, max_value=1000000, value=120000, step=5000
    )
    loan_amount_inr = st.number_input(
        "Loan Amount (INR)", min_value=10000, max_value=5000000, value=200000, step=10000
    )
    tenure_months = st.selectbox(
        "Tenure (Months)", options=[12, 24, 36, 48, 60], index=2
    )
    credit_score = st.number_input(
        "Credit Score", min_value=300, max_value=900, value=780, step=10
    )
    existing_emi_inr = st.number_input(
        "Existing Monthly EMI (INR)", min_value=0, max_value=500000, value=5000, step=1000
    )
    submitted = st.form_submit_button("Evaluate Loan Application")

if submitted:
    payload = {
        "monthly_income_inr": monthly_income_inr,
        "loan_amount_inr": loan_amount_inr,
        "tenure_months": tenure_months,
        "credit_score": credit_score,
        "existing_emi_inr": existing_emi_inr,
    }
    result = get_score(payload)
    prob = result["default_probability"]
    decision = result["decision"]

    if decision == "Approve":
        st.success(f"Decision: {decision} (Default Probability: {prob:.3f})")
    elif decision == "Review":
        st.warning(f"Decision: {decision} (Default Probability: {prob:.3f})")
    else:
        st.error(f"Decision: {decision} (Default Probability: {prob:.3f})")

import os
import requests
import streamlit as st

st.set_page_config(page_title="Loan Risk Scorer")
st.title("Loan Risk Scorer")

monthly_income_inr = st.number_input("Monthly Income (INR)", min_value=1000.0, value=120000.0, step=5000.0)
loan_amount_inr = st.number_input("Loan Amount (INR)", min_value=5000.0, value=200000.0, step=10000.0)
tenure_months = st.selectbox("Tenure (Months)", [12, 24, 36, 48, 60], index=2)
credit_score = st.number_input("Credit Score", min_value=300, max_value=900, value=780, step=10)
existing_emi_inr = st.number_input("Existing EMI (INR)", min_value=0.0, value=5000.0, step=1000.0)

if st.button("Check Risk"):
    payload = {
        "monthly_income_inr": monthly_income_inr,
        "loan_amount_inr": loan_amount_inr,
        "tenure_months": tenure_months,
        "credit_score": credit_score,
        "existing_emi_inr": existing_emi_inr,
    }

    api_url = os.environ.get("API_URL")
    if api_url:
        resp = requests.post(api_url, json=payload, timeout=10)
        resp.raise_for_status()
        result = resp.json()
    else:
        from scoring import score_application
        result = score_application(payload)

    prob = result["default_probability"]
    decision = result["decision"]

    if decision == "Approve":
        st.success(f"Decision: {decision} (Default Probability: {prob})")
    elif decision == "Review":
        st.warning(f"Decision: {decision} (Default Probability: {prob})")
    else:
        st.error(f"Decision: {decision} (Default Probability: {prob})")
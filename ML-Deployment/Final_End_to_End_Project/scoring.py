from pathlib import Path

import joblib
import pandas as pd

FEATURE_COLUMNS = [
    "monthly_income_inr",
    "loan_amount_inr",
    "tenure_months",
    "credit_score",
    "existing_emi_inr",
]
MODEL_PATH = Path(__file__).resolve().parent / "loan_model.joblib"

_model = joblib.load(MODEL_PATH)


def score_application(data: dict) -> dict:
    """Score a single loan application and return default probability and decision."""
    row = pd.DataFrame([data], columns=FEATURE_COLUMNS)
    prob = round(float(_model.predict_proba(row)[0, 1]), 3)

    if prob < 0.30:
        decision = "Approve"
    elif prob < 0.60:
        decision = "Review"
    else:
        decision = "Reject"

    return {
        "default_probability": prob,
        "decision": decision,
    }

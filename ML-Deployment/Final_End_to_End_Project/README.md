# Aarav FinServe NBFC — Loan Risk App (`loan_risk_app`)

End-to-end loan default risk scoring project with a trained Random Forest model, shared scoring logic, FastAPI service, and Streamlit frontend.

## Live Demo (Streamlit Community Cloud)
- URL: `<add-your-streamlit-cloud-url-here>`

## Sample Test Applications & Results

| Monthly Income (INR) | Loan Amount (INR) | Tenure (Months) | Credit Score | Existing EMI (INR) | Default Probability | Decision |
|---:|---:|---:|---:|---:|---:|:---|
| 120,000 | 200,000 | 36 | 780 | 5,000 | 0.053 | Approve |
| 45,000 | 250,000 | 24 | 600 | 8,000 | 0.330 | Review |
| 22,000 | 400,000 | 12 | 450 | 9,000 | 0.932 | Reject |

## Project Steps (Training to Deployment)
1. **Data Generation & Training (`loan_risk_training.ipynb`):** Generated 4,000 synthetic NBFC loan applications (`np.random.default_rng(42)`), trained `RandomForestClassifier(n_estimators=100, max_depth=6, class_weight='balanced', random_state=42)` on a stratified 80/20 split (`Accuracy: 0.81`), and saved `loan_model.joblib`.
2. **Shared Scoring Module (`scoring.py`):** Loads `loan_model.joblib` once and exposes `score_application(data)` returning `default_probability` (rounded to 3 decimals) and decision (`Approve` < 0.30, `Review` 0.30–0.599, `Reject` >= 0.60).
3. **FastAPI Service (`api.py`):** Exposes a Pydantic-validated `POST /score` endpoint calling `score_application`.
4. **Dual-Mode Streamlit App (`app.py`):** Renders the 5-input form; sends requests to `API_URL/score` when `API_URL` is set, or calls `score_application` directly when unset.
5. **Cloud Deployment:** Deployed `app.py` on Streamlit Community Cloud using `requirements.txt` (without `fastapi` or `uvicorn`, with `scikit-learn==1.7.2` pinned).

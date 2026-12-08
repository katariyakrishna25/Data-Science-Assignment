from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel, Field

from scoring import score_application

app = FastAPI(title="Aarav FinServe Loan Risk API")


class LoanApplication(BaseModel):
    monthly_income_inr: float = Field(..., gt=0)
    loan_amount_inr: float = Field(..., gt=0)
    tenure_months: Literal[12, 24, 36, 48, 60]
    credit_score: int = Field(..., ge=300, le=900)
    existing_emi_inr: float = Field(..., ge=0)


@app.get("/health")
def health():
    """Return service health status."""
    return {"status": "ok"}


@app.post("/score")
def score(application: LoanApplication):
    """Score a loan application via the shared scoring module."""
    return score_application(application.model_dump())

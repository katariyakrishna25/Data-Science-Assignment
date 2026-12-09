from fastapi import FastAPI
from pydantic import BaseModel, Field
from scoring import score_application

app = FastAPI()


class LoanApplication(BaseModel):
    monthly_income_inr: float = Field(gt=0)
    loan_amount_inr: float = Field(gt=0)
    tenure_months: int = Field(gt=0)
    credit_score: int = Field(ge=300, le=900)
    existing_emi_inr: float = Field(ge=0)


@app.post("/score")
def score(app_data: LoanApplication):
    return score_application(app_data.model_dump())
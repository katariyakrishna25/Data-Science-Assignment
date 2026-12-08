from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

MODEL_VERSION = "v1"
FEATURE_COLUMNS = [
    "age_years",
    "km_driven",
    "engine_cc",
    "owner_count",
    "brand_tier",
]
MODEL_PATH = Path(__file__).resolve().parent / "models" / "bike_price_v1.joblib"

app = FastAPI(title="Bike Price Prediction API")
model = joblib.load(MODEL_PATH)


class BikeListing(BaseModel):
    age_years: float = Field(..., ge=0, le=30)
    km_driven: float = Field(..., ge=0)
    engine_cc: float = Field(..., ge=70, le=500)
    owner_count: int = Field(..., ge=1, le=5)
    brand_tier: int = Field(..., ge=1, le=3)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Return a simplified 422 JSON payload listing invalid field names."""
    fields = []
    for err in exc.errors():
        loc = err.get("loc", ())
        if loc:
            fields.append(str(loc[-1]))
    return JSONResponse(
        status_code=422,
        content={"error": "invalid_input", "fields": fields},
    )


@app.get("/health")
def health():
    """Return service health and loaded model version."""
    return {"status": "ok", "model_version": MODEL_VERSION}


@app.post("/predict")
def predict(listing: BikeListing):
    """Predict used two-wheeler price in INR for a validated listing."""
    payload = listing.model_dump()
    input_df = pd.DataFrame([payload], columns=FEATURE_COLUMNS)
    pred_inr = int(round(float(model.predict(input_df)[0])))
    return {
        "predicted_price_inr": pred_inr,
        "model_version": MODEL_VERSION,
    }

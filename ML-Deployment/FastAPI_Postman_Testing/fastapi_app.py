import joblib
import pandas as pd
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

app = FastAPI()

MODEL_VERSION = "v1"
COLS = ["age_years", "km_driven", "engine_cc", "owner_count", "brand_tier"]
model = joblib.load("models/bike_price_v1.joblib")


class BikeListing(BaseModel):
    age_years: float = Field(ge=0, le=30)
    km_driven: float = Field(ge=0)
    engine_cc: float = Field(ge=70, le=500)
    owner_count: int = Field(ge=1, le=5)
    brand_tier: int = Field(ge=1, le=3)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    bad_fields = []
    for err in exc.errors():
        loc = err.get("loc", [])
        if loc:
            field_name = str(loc[-1])
            if field_name not in bad_fields:
                bad_fields.append(field_name)

    return JSONResponse(
        status_code=422,
        content={"error": "invalid_input", "fields": bad_fields},
    )


@app.get("/health")
def health():
    return {"status": "ok", "model_version": MODEL_VERSION}


@app.post("/predict")
def predict(item: BikeListing):
    row = pd.DataFrame(
        [[item.age_years, item.km_driven, item.engine_cc, item.owner_count, item.brand_tier]],
        columns=COLS,
    )
    pred = round(float(model.predict(row)[0]))
    return {"predicted_price_inr": pred, "model_version": MODEL_VERSION}
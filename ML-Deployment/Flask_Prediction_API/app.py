import math
import numbers
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, request

MODEL_VERSION = "v1"
FEATURE_COLUMNS = [
    "age_years",
    "km_driven",
    "engine_cc",
    "owner_count",
    "brand_tier",
]
MODEL_PATH = Path(__file__).resolve().parent / "models" / "bike_price_v1.joblib"

app = Flask(__name__)
model = joblib.load(MODEL_PATH)


def validate_listing(record):
    """Validate a single bike listing payload and return an error message or None."""
    if not isinstance(record, dict):
        return "Each listing must be a JSON object."

    for field in FEATURE_COLUMNS:
        if field not in record:
            return f"Missing required field: '{field}'."

    for field in FEATURE_COLUMNS:
        val = record[field]
        if isinstance(val, bool) or not isinstance(val, numbers.Real) or not math.isfinite(val):
            return f"Field '{field}' must be a finite number."

    if not (0 <= record["age_years"] <= 30):
        return "Field 'age_years' must be between 0 and 30."

    if record["km_driven"] < 0:
        return "Field 'km_driven' cannot be negative."

    return None


@app.route("/health", methods=["GET"])
def health():
    """Return service health and loaded model version."""
    return jsonify({"status": "ok", "model_version": MODEL_VERSION})


@app.route("/predict", methods=["POST"])
def predict():
    """Predict used two-wheeler price for a single listing."""
    payload = request.get_json(silent=True)
    if payload is None:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    err = validate_listing(payload)
    if err is not None:
        return jsonify({"error": err}), 400

    input_df = pd.DataFrame([payload], columns=FEATURE_COLUMNS)
    pred_inr = int(round(float(model.predict(input_df)[0])))

    return jsonify({
        "predicted_price_inr": pred_inr,
        "model_version": MODEL_VERSION,
    })


@app.route("/predict_batch", methods=["POST"])
def predict_batch():
    """Predict used two-wheeler prices for up to 100 listings in one call."""
    payload = request.get_json(silent=True)
    if payload is None or not isinstance(payload, list):
        return jsonify({"error": "Request body must be a JSON list."}), 400

    if len(payload) == 0:
        return jsonify({"error": "Batch list cannot be empty."}), 400

    if len(payload) > 100:
        return jsonify({"error": "Batch size cannot exceed 100 listings."}), 400

    for idx, item in enumerate(payload):
        err = validate_listing(item)
        if err is not None:
            return jsonify({"error": f"Item {idx}: {err}"}), 400

    input_df = pd.DataFrame(payload, columns=FEATURE_COLUMNS)
    preds = [int(round(float(val))) for val in model.predict(input_df)]

    return jsonify({
        "predicted_prices_inr": preds,
        "model_version": MODEL_VERSION,
    })


if __name__ == "__main__":
    app.run(port=5000)

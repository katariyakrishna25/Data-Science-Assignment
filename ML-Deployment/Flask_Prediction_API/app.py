import joblib
import pandas as pd
from flask import Flask, jsonify, request

app = Flask(__name__)

MODEL_VERSION = "v1"
COLS = ["age_years", "km_driven", "engine_cc", "owner_count", "brand_tier"]
model = joblib.load("models/bike_price_v1.joblib")


def validate_item(d):
    if not isinstance(d, dict):
        return "Body must be JSON object"
    for c in COLS:
        if c not in d:
            return f"Missing {c}"
        v = d[c]
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            return f"{c} must be a number"
    if not (0 <= d["age_years"] <= 30):
        return "age_years must be between 0 and 30"
    if d["km_driven"] < 0:
        return "km_driven cannot be negative"
    return None


@app.get("/health")
def health():
    return jsonify({"status": "ok", "model_version": MODEL_VERSION})


@app.post("/predict")
def predict():
    data = request.get_json(silent=True)
    err = validate_item(data)
    if err:
        return jsonify({"error": err}), 400

    row = pd.DataFrame([[data[c] for c in COLS]], columns=COLS)
    pred = round(float(model.predict(row)[0]))
    return jsonify({"predicted_price_inr": pred, "model_version": MODEL_VERSION})


@app.post("/predict_batch")
def predict_batch():
    data = request.get_json(silent=True)
    if not isinstance(data, list) or len(data) == 0 or len(data) > 100:
        return jsonify({"error": "Send a list of 1 to 100 items"}), 400

    rows = []
    for item in data:
        err = validate_item(item)
        if err:
            return jsonify({"error": err}), 400
        rows.append([item[c] for c in COLS])

    df = pd.DataFrame(rows, columns=COLS)
    preds = [round(float(x)) for x in model.predict(df)]
    return jsonify({"predicted_prices_inr": preds, "model_version": MODEL_VERSION})


if __name__ == "__main__":
    app.run(port=5000)
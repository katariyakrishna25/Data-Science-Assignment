from app import app

client = app.test_client()

# 1. Valid input (4, 32000, 150, 1, 2)
good = {
    "age_years": 4,
    "km_driven": 32000,
    "engine_cc": 150,
    "owner_count": 1,
    "brand_tier": 2,
}
r = client.post("/predict", json=good)
print("Valid:", r.status_code, r.get_json())
assert r.status_code == 200

# 2. Bad inputs -> sab 400 aane chahiye
assert client.post("/predict", json={"age_years": 4, "km_driven": 32000}).status_code == 400
assert client.post("/predict", json={**good, "age_years": "bad"}).status_code == 400
assert client.post("/predict", json={**good, "age_years": 35}).status_code == 400
assert client.post("/predict", json={**good, "km_driven": -10}).status_code == 400
assert client.post("/predict", data="not json", content_type="application/json").status_code == 400

# 3. Batch checks
assert client.post("/predict_batch", json=[]).status_code == 400
assert client.post("/predict_batch", json=[good] * 101).status_code == 400

three = [
    good,
    {"age_years": 2, "km_driven": 12000, "engine_cc": 125, "owner_count": 1, "brand_tier": 1},
    {"age_years": 6, "km_driven": 40000, "engine_cc": 200, "owner_count": 2, "brand_tier": 3},
]
single_vals = [client.post("/predict", json=x).get_json()["predicted_price_inr"] for x in three]
batch_r = client.post("/predict_batch", json=three)
assert batch_r.status_code == 200
assert batch_r.get_json()["predicted_prices_inr"] == single_vals
print("Batch match:", single_vals)
print("ALL PASSED")
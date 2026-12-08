from app import app

client = app.test_client()

# 1. GET /health
health_resp = client.get("/health")
print("GET /health:", health_resp.status_code, health_resp.get_json())
assert health_resp.status_code == 200
assert health_resp.get_json()["status"] == "ok"
assert health_resp.get_json()["model_version"] == "v1"

# 2. Valid POST /predict with exact input: 4, 32000, 150, 1, 2
valid_listing = {
    "age_years": 4,
    "km_driven": 32000,
    "engine_cc": 150,
    "owner_count": 1,
    "brand_tier": 2,
}
valid_resp = client.post("/predict", json=valid_listing)
print("POST /predict (valid):", valid_resp.status_code, valid_resp.get_json())
assert valid_resp.status_code == 200
assert "predicted_price_inr" in valid_resp.get_json()

# 3. Bad input tests (all must return 400)
bad_cases = [
    ("Missing field", {"age_years": 4, "km_driven": 32000, "engine_cc": 150, "owner_count": 1}),
    ("Non-numeric value", {"age_years": "four", "km_driven": 32000, "engine_cc": 150, "owner_count": 1, "brand_tier": 2}),
    ("age_years > 30", {"age_years": 35, "km_driven": 32000, "engine_cc": 150, "owner_count": 1, "brand_tier": 2}),
    ("Negative km_driven", {"age_years": 4, "km_driven": -500, "engine_cc": 150, "owner_count": 1, "brand_tier": 2}),
]

for label, payload in bad_cases:
    resp = client.post("/predict", json=payload)
    print(f"POST /predict ({label}):", resp.status_code, resp.get_json())
    assert resp.status_code == 400
    assert "error" in resp.get_json()

# Not-JSON request body test
non_json_resp = client.post(
    "/predict",
    data="not a json body",
    content_type="text/plain",
)
print("POST /predict (non-JSON):", non_json_resp.status_code, non_json_resp.get_json())
assert non_json_resp.status_code == 400
assert "error" in non_json_resp.get_json()

# 4. POST /predict_batch test (3 listings vs 3 separate /predict calls)
three_listings = [
    {"age_years": 4, "km_driven": 32000, "engine_cc": 150, "owner_count": 1, "brand_tier": 2},
    {"age_years": 2, "km_driven": 12000, "engine_cc": 350, "owner_count": 1, "brand_tier": 3},
    {"age_years": 10, "km_driven": 68000, "engine_cc": 110, "owner_count": 2, "brand_tier": 1},
]

single_prices = []
for item in three_listings:
    r = client.post("/predict", json=item)
    assert r.status_code == 200
    single_prices.append(r.get_json()["predicted_price_inr"])

batch_resp = client.post("/predict_batch", json=three_listings)
print("POST /predict_batch (3 listings):", batch_resp.status_code, batch_resp.get_json())
assert batch_resp.status_code == 200
assert batch_resp.get_json()["predicted_prices_inr"] == single_prices

# Batch edge cases: empty list and > 100 items
empty_batch_resp = client.post("/predict_batch", json=[])
print("POST /predict_batch (empty):", empty_batch_resp.status_code, empty_batch_resp.get_json())
assert empty_batch_resp.status_code == 400

over_limit_resp = client.post("/predict_batch", json=[valid_listing] * 101)
print("POST /predict_batch (>100 items):", over_limit_resp.status_code, over_limit_resp.get_json())
assert over_limit_resp.status_code == 400

print("\nALL FLASK API TESTS PASSED!")

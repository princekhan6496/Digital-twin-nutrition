from tests.conftest import register_user, auth_header


def test_simulation_compares_baseline_and_scenario(client):
    patient = register_user(client, "sim1@test.com", "patient", height_cm=175, sex="male")
    token = patient["access_token"]
    patient_id = client.get("/api/patients", headers=auth_header(token)).json()[0]["id"]

    response = client.post("/api/simulations", json={
        "patient_id": patient_id, "scenario_name": "Higher activity", "calorie_delta_pct": -10,
        "activity_delta_pct": 30, "adherence_target_pct": 90, "horizon_days": 30,
    }, headers=auth_header(token))
    assert response.status_code == 201
    body = response.json()
    assert len(body["baseline_trajectory"]) > 0
    assert len(body["scenario_trajectory"]) > 0
    assert "disclaimer" in body["summary"]


def test_simulation_listed_for_patient(client):
    patient = register_user(client, "sim2@test.com", "patient")
    token = patient["access_token"]
    patient_id = client.get("/api/patients", headers=auth_header(token)).json()[0]["id"]

    client.post("/api/simulations", json={
        "patient_id": patient_id, "scenario_name": "Test scenario", "calorie_delta_pct": 0,
        "activity_delta_pct": 0, "adherence_target_pct": 100, "horizon_days": 14,
    }, headers=auth_header(token))
    response = client.get(f"/api/simulations/patient/{patient_id}", headers=auth_header(token))
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_simulation_trajectory_starts_at_day_zero_and_is_chained(client):
    patient = register_user(client, "sim3@test.com", "patient", height_cm=170, sex="female")
    token = patient["access_token"]
    patient_id = client.get("/api/patients", headers=auth_header(token)).json()[0]["id"]

    response = client.post("/api/simulations", json={
        "patient_id": patient_id, "scenario_name": "Calorie deficit", "calorie_delta_pct": -20,
        "activity_delta_pct": 0, "adherence_target_pct": 95, "horizon_days": 60,
    }, headers=auth_header(token))
    assert response.status_code == 201
    body = response.json()

    days = [p["day"] for p in body["scenario_trajectory"]]
    assert days[0] == 0
    assert days == sorted(days)
    assert days[-1] == 60

    twin_response = client.get(f"/api/patients/{patient_id}/digital-twin", headers=auth_header(token))
    starting_weight = twin_response.json()["weight_kg"]
    assert body["scenario_trajectory"][0]["predicted_weight_kg"] == starting_weight

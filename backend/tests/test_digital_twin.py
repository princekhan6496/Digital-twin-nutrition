from tests.conftest import register_user, auth_header


def test_digital_twin_created_on_first_access(client):
    patient = register_user(client, "twin1@test.com", "patient", height_cm=170, sex="male")
    patient_id = client.get("/api/patients", headers=auth_header(patient["access_token"])).json()[0]["id"]
    response = client.get(f"/api/patients/{patient_id}/digital-twin", headers=auth_header(patient["access_token"]))
    assert response.status_code == 200
    body = response.json()
    assert body["bmi"] > 0
    assert body["is_current"] is True


def test_digital_twin_updates_on_weight_log(client):
    patient = register_user(client, "twin2@test.com", "patient", height_cm=165, sex="female")
    token = patient["access_token"]
    patient_id = client.get("/api/patients", headers=auth_header(token)).json()[0]["id"]
    client.get(f"/api/patients/{patient_id}/digital-twin", headers=auth_header(token))

    response = client.post("/api/weight-log", json={"patient_id": patient_id, "log_date": "2026-01-01", "weight_kg": 62.5},
                            headers=auth_header(token))
    assert response.status_code == 201

    history = client.get(f"/api/patients/{patient_id}/digital-twin/history", headers=auth_header(token)).json()
    assert len(history) >= 2
    assert history[0]["weight_kg"] == 62.5


def test_only_one_current_state_at_a_time(client):
    patient = register_user(client, "twin3@test.com", "patient")
    token = patient["access_token"]
    patient_id = client.get("/api/patients", headers=auth_header(token)).json()[0]["id"]
    client.post(f"/api/patients/{patient_id}/digital-twin/refresh", headers=auth_header(token))
    client.post(f"/api/patients/{patient_id}/digital-twin/refresh", headers=auth_header(token))
    history = client.get(f"/api/patients/{patient_id}/digital-twin/history", headers=auth_header(token)).json()
    current_states = [h for h in history if h["is_current"]]
    assert len(current_states) == 1

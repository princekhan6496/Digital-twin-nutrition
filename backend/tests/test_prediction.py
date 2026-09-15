from tests.conftest import register_user, auth_header


def test_weight_prediction_returns_bounds(client):
    patient = register_user(client, "pred1@test.com", "patient", height_cm=170, sex="male")
    token = patient["access_token"]
    patient_id = client.get("/api/patients", headers=auth_header(token)).json()[0]["id"]

    response = client.post("/api/predictions/weight", json={"patient_id": patient_id, "horizon_days": 30},
                            headers=auth_header(token))
    assert response.status_code == 200
    body = response.json()
    assert body["lower_bound_kg"] < body["predicted_weight_kg"] < body["upper_bound_kg"]
    assert body["model_version"] == "1.0.0"


def test_prediction_history_accumulates(client):
    patient = register_user(client, "pred2@test.com", "patient")
    token = patient["access_token"]
    patient_id = client.get("/api/patients", headers=auth_header(token)).json()[0]["id"]

    client.post("/api/predictions/weight", json={"patient_id": patient_id, "horizon_days": 30}, headers=auth_header(token))
    client.post("/api/predictions/weight", json={"patient_id": patient_id, "horizon_days": 60}, headers=auth_header(token))

    history = client.get(f"/api/predictions/{patient_id}/history", headers=auth_header(token))
    assert history.status_code == 200
    assert len(history.json()) == 2


def test_prediction_reconciled_with_actual_weight_on_new_log(client, db_session):
    import uuid
    from datetime import datetime, timedelta
    from app.models.ml import Prediction

    patient = register_user(client, "pred3@test.com", "patient", height_cm=170, sex="male")
    token = patient["access_token"]
    patient_id = client.get("/api/patients", headers=auth_header(token)).json()[0]["id"]

    pred_response = client.post("/api/predictions/weight", json={"patient_id": patient_id, "horizon_days": 7},
                                 headers=auth_header(token))
    prediction_id = pred_response.json()["id"]

    prediction_row = db_session.query(Prediction).filter(Prediction.id == uuid.UUID(prediction_id)).first()
    prediction_row.created_at = datetime.utcnow() - timedelta(days=7)
    db_session.add(prediction_row)
    db_session.commit()

    log_response = client.post("/api/weight-log", json={
        "patient_id": patient_id, "log_date": datetime.utcnow().date().isoformat(), "weight_kg": 69.5,
    }, headers=auth_header(token))
    assert log_response.status_code == 201

    db_session.refresh(prediction_row)
    assert prediction_row.actual_weight_kg == 69.5

    analytics = client.get(f"/api/analytics/{patient_id}", headers=auth_header(token))
    assert analytics.status_code == 200
    predicted_vs_actual = analytics.json()["predicted_vs_actual"]
    assert len(predicted_vs_actual) == 1
    assert predicted_vs_actual[0]["actual"] == 69.5

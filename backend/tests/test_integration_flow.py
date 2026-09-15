from tests.conftest import register_user, auth_header


def test_full_feedback_loop(client, db_session):
    from app.models.doctor import Doctor
    from app.models.patient import Patient
    from app.models.user import User

    doctor_data = register_user(client, "doc_e2e@test.com", "doctor")
    patient_data = register_user(client, "pat_e2e@test.com", "patient", height_cm=168, sex="female")

    doctor_user = db_session.query(User).filter(User.email == "doc_e2e@test.com").first()
    doctor = db_session.query(Doctor).filter(Doctor.user_id == doctor_user.id).first()
    patient_user = db_session.query(User).filter(User.email == "pat_e2e@test.com").first()
    patient = db_session.query(Patient).filter(Patient.user_id == patient_user.id).first()
    patient.doctor_id = doctor.id
    db_session.commit()

    doctor_token = auth_header(doctor_data["access_token"])
    patient_token = auth_header(patient_data["access_token"])
    patient_id = str(patient.id)

    rec = client.post("/api/doctor-recommendations", json={
        "patient_id": patient_id, "calorie_target": 1700, "protein_min_g": 65,
        "carb_min_g": 120, "carb_max_g": 260, "fat_min_g": 25, "fat_max_g": 70,
        "fiber_min_g": 22, "sodium_max_mg": 2100, "sugar_max_g": 45,
        "dietary_pattern": "omnivore", "allergies": [], "food_restrictions": [], "avoid_sugary_drinks": True,
    }, headers=doctor_token)
    assert rec.status_code == 201

    twin_before = client.get(f"/api/patients/{patient_id}/digital-twin", headers=patient_token)
    assert twin_before.status_code == 200

    plan_response = client.post("/api/diet/generate", json={"patient_id": patient_id, "days": 1}, headers=doctor_token)
    assert plan_response.status_code == 201
    plan_id = plan_response.json()["id"]

    pending = client.get("/api/diet/pending/review", headers=doctor_token)
    assert any(p["id"] == plan_id for p in pending.json())

    approved = client.post(f"/api/diet/{plan_id}/approve", json={"doctor_note": "Approved"}, headers=doctor_token)
    assert approved.json()["status"] == "APPROVED"

    current_plan = client.get(f"/api/diet/{patient_id}/current", headers=patient_token)
    assert current_plan.status_code == 200
    food_id = current_plan.json()["items"][0]["food_id"]

    log_food = client.post("/api/food-log", json={
        "patient_id": patient_id, "food_id": food_id, "log_date": "2026-01-05", "meal_type": "lunch", "servings": 1,
    }, headers=patient_token)
    assert log_food.status_code == 201

    log_weight = client.post("/api/weight-log", json={
        "patient_id": patient_id, "log_date": "2026-01-05", "weight_kg": 66.5,
    }, headers=patient_token)
    assert log_weight.status_code == 201

    log_activity = client.post("/api/activity-log", json={
        "patient_id": patient_id, "log_date": "2026-01-05", "activity_minutes": 30,
    }, headers=patient_token)
    assert log_activity.status_code == 201

    twin_after = client.get(f"/api/patients/{patient_id}/digital-twin", headers=patient_token)
    assert twin_after.json()["weight_kg"] == 66.5

    prediction = client.post("/api/predictions/weight", json={"patient_id": patient_id, "horizon_days": 30}, headers=patient_token)
    assert prediction.status_code == 200

    simulation = client.post("/api/simulations", json={
        "patient_id": patient_id, "scenario_name": "Improved adherence", "calorie_delta_pct": 0,
        "activity_delta_pct": 10, "adherence_target_pct": 95, "horizon_days": 30,
    }, headers=patient_token)
    assert simulation.status_code == 201

    analytics = client.get(f"/api/analytics/{patient_id}", headers=patient_token)
    assert analytics.status_code == 200
    assert analytics.json()["total_plans"] == 1
    assert analytics.json()["approved_plans"] == 1

    history = client.get(f"/api/patients/{patient_id}/digital-twin/history", headers=patient_token)
    assert len(history.json()) >= 3

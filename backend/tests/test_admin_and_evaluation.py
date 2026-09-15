from tests.conftest import register_user, auth_header


def test_admin_endpoints_require_admin_role(client):
    doctor = register_user(client, "doc.admin@test.com", "doctor")
    response = client.get("/api/admin/users", headers=auth_header(doctor["access_token"]))
    assert response.status_code == 403


def test_admin_can_view_system_data(client):
    admin = register_user(client, "root@test.com", "admin")
    response = client.get("/api/admin/system-analytics", headers=auth_header(admin["access_token"]))
    assert response.status_code == 200
    body = response.json()
    assert "total_users" in body and body["total_users"] >= 1

    versions = client.get("/api/admin/model-versions", headers=auth_header(admin["access_token"]))
    assert versions.status_code == 200
    assert versions.json()[0]["algorithm"] == "RandomForestRegressor"


def test_evaluation_compares_strategies(client, db_session):
    doctor_data = register_user(client, "eval.doc@test.com", "doctor")
    doctor_header = auth_header(doctor_data["access_token"])
    patient_data = register_user(client, "eval.patient@test.com", "patient")

    import uuid
    from app.models.patient import Patient
    from app.models.doctor import Doctor
    patient = db_session.query(Patient).filter(Patient.user_id == uuid.UUID(patient_data["user_id"])).first()
    doctor = db_session.query(Doctor).filter(Doctor.user_id == uuid.UUID(doctor_data["user_id"])).first()
    patient.doctor_id = doctor.id
    db_session.commit()

    rec_payload = {
        "patient_id": str(patient.id), "calorie_target": 2000, "protein_min_g": 70,
        "carb_min_g": 150, "carb_max_g": 280, "fat_min_g": 30, "fat_max_g": 80,
        "fiber_min_g": 25, "sodium_max_mg": 2000, "sugar_max_g": 40, "dietary_pattern": "omnivore",
    }
    client.post("/api/doctor-recommendations", json=rec_payload, headers=doctor_header)

    response = client.get(f"/api/analytics/{patient.id}/evaluation", headers=doctor_header)
    assert response.status_code == 200
    body = response.json()
    assert set(body.keys()) == {"random_baseline", "rule_based", "optimization_only", "optimization_with_twin_feedback"}
    assert body["optimization_with_twin_feedback"]["feasible"] is True
    assert body["optimization_with_twin_feedback"]["sodium_compliant"] is True

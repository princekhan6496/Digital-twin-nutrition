from tests.conftest import register_user, auth_header


def test_public_registration_ignores_role_escalation_attempt(client):
    response = client.post("/api/auth/register", json={
        "email": "attacker@test.com", "password": "TestPass123", "full_name": "Attacker",
        "role": "admin",
    })
    assert response.status_code == 200
    body = response.json()
    assert body["role"] == "patient"


def test_public_registration_has_no_role_field_in_schema():
    from app.schemas.auth import PatientRegisterRequest
    assert "role" not in PatientRegisterRequest.model_fields


def test_doctor_creation_requires_admin(client):
    patient = register_user(client, "not.admin@test.com", "patient")
    response = client.post("/api/auth/doctors", json={
        "email": "sneaky.doctor@test.com", "password": "TestPass123", "full_name": "Sneaky",
    }, headers=auth_header(patient["access_token"]))
    assert response.status_code == 403


def test_admin_can_create_doctor(client):
    admin = register_user(client, "real.admin@test.com", "admin")
    response = client.post("/api/auth/doctors", json={
        "email": "new.doctor@test.com", "password": "TestPass123", "full_name": "Dr New",
        "specialization": "Nutrition",
    }, headers=auth_header(admin["access_token"]))
    assert response.status_code == 201
    assert response.json()["role"] == "doctor"

    login = client.post("/api/auth/login", json={"email": "new.doctor@test.com", "password": "TestPass123"})
    assert login.status_code == 200
    assert login.json()["role"] == "doctor"

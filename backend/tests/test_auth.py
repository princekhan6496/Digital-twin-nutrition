from tests.conftest import register_user, auth_header


def test_register_and_login(client):
    data = register_user(client, "doc1@test.com", "doctor")
    assert data["role"] == "doctor"

    response = client.post("/api/auth/login", json={"email": "doc1@test.com", "password": "TestPass123"})
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_wrong_password_rejected(client):
    register_user(client, "doc2@test.com", "doctor")
    response = client.post("/api/auth/login", json={"email": "doc2@test.com", "password": "WrongPass"})
    assert response.status_code == 401


def test_duplicate_registration_rejected(client):
    register_user(client, "doc3@test.com", "doctor")
    response = client.post("/api/auth/register", json={
        "email": "doc3@test.com", "password": "TestPass123", "full_name": "Dup", "role": "doctor",
    })
    assert response.status_code == 409


def test_patient_registration_creates_profile(client):
    data = register_user(client, "pat1@test.com", "patient", height_cm=170, sex="female")
    response = client.get("/api/patients", headers=auth_header(data["access_token"]))
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["profile"] is not None


def test_unauthenticated_access_rejected(client):
    response = client.get("/api/patients")
    assert response.status_code == 401

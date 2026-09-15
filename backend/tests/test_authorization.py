from tests.conftest import register_user, auth_header


def test_patient_cannot_access_other_patient(client):
    doctor = register_user(client, "doc_iso@test.com", "doctor")
    p1 = register_user(client, "pat_iso1@test.com", "patient")
    p2 = register_user(client, "pat_iso2@test.com", "patient")

    p1_id = client.get("/api/patients", headers=auth_header(p1["access_token"])).json()[0]["id"]
    response = client.get(f"/api/patients/{p1_id}", headers=auth_header(p2["access_token"]))
    assert response.status_code == 403


def test_doctor_cannot_access_unassigned_patient(client):
    doctor1 = register_user(client, "doc_iso_a@test.com", "doctor")
    doctor2 = register_user(client, "doc_iso_b@test.com", "doctor")
    patient = register_user(client, "pat_iso3@test.com", "patient")

    patient_id = client.get("/api/patients", headers=auth_header(patient["access_token"])).json()[0]["id"]
    response = client.get(f"/api/patients/{patient_id}", headers=auth_header(doctor1["access_token"]))
    assert response.status_code == 403


def test_patient_can_access_own_data(client):
    patient = register_user(client, "pat_iso4@test.com", "patient")
    patient_id = client.get("/api/patients", headers=auth_header(patient["access_token"])).json()[0]["id"]
    response = client.get(f"/api/patients/{patient_id}", headers=auth_header(patient["access_token"]))
    assert response.status_code == 200

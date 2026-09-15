from tests.conftest import register_user, auth_header


def _setup_patient_with_recommendation(client, db_session, doctor_email, patient_email):
    from app.models.doctor import Doctor
    from app.models.patient import Patient
    from app.models.user import User

    doctor_data = register_user(client, doctor_email, "doctor")
    register_user(client, patient_email, "patient")

    doctor_user = db_session.query(User).filter(User.email == doctor_email).first()
    doctor = db_session.query(Doctor).filter(Doctor.user_id == doctor_user.id).first()
    patient_user = db_session.query(User).filter(User.email == patient_email).first()
    patient = db_session.query(Patient).filter(Patient.user_id == patient_user.id).first()
    patient.doctor_id = doctor.id
    db_session.commit()

    rec_payload = {
        "patient_id": str(patient.id), "calorie_target": 2000, "protein_min_g": 60,
        "carb_min_g": 120, "carb_max_g": 300, "fat_min_g": 20, "fat_max_g": 90,
        "fiber_min_g": 20, "sodium_max_mg": 2500, "sugar_max_g": 50,
        "dietary_pattern": "omnivore", "allergies": [], "food_restrictions": [],
    }
    client.post("/api/doctor-recommendations", json=rec_payload, headers=auth_header(doctor_data["access_token"]))
    return doctor_data, patient


def test_modify_recalculates_totals_and_scores(client, db_session):
    doctor_data, patient = _setup_patient_with_recommendation(client, db_session, "doc_modify@test.com", "pat_modify@test.com")

    generated = client.post("/api/diet/generate", json={"patient_id": str(patient.id), "days": 1},
                             headers=auth_header(doctor_data["access_token"]))
    assert generated.status_code == 201
    plan = generated.json()
    assert len(plan["items"]) >= 2

    original_calories = plan["total_calories"]
    original_protein = plan["total_protein_g"]
    removed_item = plan["items"][0]

    modify_response = client.post(
        f"/api/diet/{plan['id']}/modify",
        json={"doctor_note": "Removed one item", "item_ids_to_remove": [removed_item["id"]]},
        headers=auth_header(doctor_data["access_token"]),
    )
    assert modify_response.status_code == 200
    modified_plan = modify_response.json()

    assert modified_plan["status"] == "MODIFIED"
    assert len(modified_plan["items"]) == len(plan["items"]) - 1
    remaining_calories = sum(item["calories"] for item in modified_plan["items"])
    remaining_protein = sum(item["protein_g"] for item in modified_plan["items"])

    assert abs(modified_plan["total_calories"] - remaining_calories) < 1.0
    assert abs(modified_plan["total_protein_g"] - remaining_protein) < 1.0
    assert modified_plan["total_calories"] != original_calories
    assert modified_plan["total_protein_g"] <= original_protein


def test_modify_to_empty_plan_zeroes_out_scores(client, db_session):
    doctor_data, patient = _setup_patient_with_recommendation(client, db_session, "doc_modify_empty@test.com", "pat_modify_empty@test.com")

    generated = client.post("/api/diet/generate", json={"patient_id": str(patient.id), "days": 1},
                             headers=auth_header(doctor_data["access_token"]))
    plan = generated.json()
    all_item_ids = [item["id"] for item in plan["items"]]

    modify_response = client.post(
        f"/api/diet/{plan['id']}/modify",
        json={"doctor_note": "Removed everything", "item_ids_to_remove": all_item_ids},
        headers=auth_header(doctor_data["access_token"]),
    )
    assert modify_response.status_code == 200
    modified_plan = modify_response.json()
    assert modified_plan["items"] == []
    assert modified_plan["total_calories"] == 0
    assert modified_plan["overall_score"] == 0

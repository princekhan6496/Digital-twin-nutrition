from tests.conftest import register_user, auth_header


def test_recommendation_and_diet_generation_flow(client, db_session):
    from app.models.doctor import Doctor
    from app.models.patient import Patient
    from app.models.user import User

    doctor_data = register_user(client, "doc_flow@test.com", "doctor")
    patient_data = register_user(client, "pat_flow@test.com", "patient")

    doctor_user = db_session.query(User).filter(User.email == "doc_flow@test.com").first()
    doctor = db_session.query(Doctor).filter(Doctor.user_id == doctor_user.id).first()
    patient_user = db_session.query(User).filter(User.email == "pat_flow@test.com").first()
    patient = db_session.query(Patient).filter(Patient.user_id == patient_user.id).first()
    patient.doctor_id = doctor.id
    db_session.commit()

    rec_payload = {
        "patient_id": str(patient.id), "calorie_target": 1800, "protein_min_g": 70,
        "carb_min_g": 150, "carb_max_g": 280, "fat_min_g": 30, "fat_max_g": 80,
        "fiber_min_g": 25, "sodium_max_mg": 2000, "sugar_max_g": 40,
        "dietary_pattern": "omnivore", "allergies": [], "food_restrictions": [], "avoid_sugary_drinks": True,
    }
    response = client.post("/api/doctor-recommendations", json=rec_payload, headers=auth_header(doctor_data["access_token"]))
    assert response.status_code == 201

    response = client.post("/api/diet/generate", json={"patient_id": str(patient.id), "days": 1},
                            headers=auth_header(doctor_data["access_token"]))
    assert response.status_code == 201
    plan = response.json()
    assert plan["status"] == "PENDING_REVIEW"
    assert abs(plan["total_calories"] - 1800) < 400
    assert len(plan["items"]) > 0
    assert len(plan["explanations"]) > 0

    approve_response = client.post(f"/api/diet/{plan['id']}/approve", json={"doctor_note": "Looks good"},
                                    headers=auth_header(doctor_data["access_token"]))
    assert approve_response.status_code == 200
    assert approve_response.json()["status"] == "APPROVED"

    current = client.get(f"/api/diet/{patient.id}/current", headers=auth_header(patient_data["access_token"]))
    assert current.status_code == 200
    assert current.json()["status"] == "APPROVED"


def test_infeasible_diet_returns_clear_error(client, db_session):
    from app.models.doctor import Doctor
    from app.models.patient import Patient
    from app.models.user import User

    doctor_data = register_user(client, "doc_infeasible@test.com", "doctor")
    patient_data = register_user(client, "pat_infeasible@test.com", "patient")

    doctor_user = db_session.query(User).filter(User.email == "doc_infeasible@test.com").first()
    doctor = db_session.query(Doctor).filter(Doctor.user_id == doctor_user.id).first()
    patient_user = db_session.query(User).filter(User.email == "pat_infeasible@test.com").first()
    patient = db_session.query(Patient).filter(Patient.user_id == patient_user.id).first()
    patient.doctor_id = doctor.id
    db_session.commit()

    rec_payload = {
        "patient_id": str(patient.id), "calorie_target": 1800, "protein_min_g": 70,
        "carb_min_g": 150, "carb_max_g": 280, "fat_min_g": 30, "fat_max_g": 80,
        "fiber_min_g": 25, "sodium_max_mg": 2000, "sugar_max_g": 40,
        "dietary_pattern": "omnivore", "allergies": [],
        "food_restrictions": ["grain", "dairy", "protein", "fat", "beverage", "vegetable"], "avoid_sugary_drinks": True,
    }
    client.post("/api/doctor-recommendations", json=rec_payload, headers=auth_header(doctor_data["access_token"]))
    response = client.post("/api/diet/generate", json={"patient_id": str(patient.id), "days": 1},
                            headers=auth_header(doctor_data["access_token"]))
    assert response.status_code == 422
    assert "feasible" in response.json()["detail"].lower() or "no compliant foods" in response.json()["detail"].lower()


def test_allergy_excluded_from_generated_plan(client, db_session):
    from app.models.doctor import Doctor
    from app.models.patient import Patient
    from app.models.user import User
    from app.models.nutrition import Food

    doctor_data = register_user(client, "doc_allergy@test.com", "doctor")
    patient_data = register_user(client, "pat_allergy@test.com", "patient")

    doctor_user = db_session.query(User).filter(User.email == "doc_allergy@test.com").first()
    doctor = db_session.query(Doctor).filter(Doctor.user_id == doctor_user.id).first()
    patient_user = db_session.query(User).filter(User.email == "pat_allergy@test.com").first()
    patient = db_session.query(Patient).filter(Patient.user_id == patient_user.id).first()
    patient.doctor_id = doctor.id
    db_session.commit()

    rec_payload = {
        "patient_id": str(patient.id), "calorie_target": 1800, "protein_min_g": 60,
        "carb_min_g": 100, "carb_max_g": 300, "fat_min_g": 20, "fat_max_g": 90,
        "fiber_min_g": 20, "sodium_max_mg": 2500, "sugar_max_g": 50,
        "dietary_pattern": "omnivore", "allergies": ["peanut"], "food_restrictions": [], "avoid_sugary_drinks": False,
    }
    client.post("/api/doctor-recommendations", json=rec_payload, headers=auth_header(doctor_data["access_token"]))
    response = client.post("/api/diet/generate", json={"patient_id": str(patient.id), "days": 1},
                            headers=auth_header(doctor_data["access_token"]))
    assert response.status_code == 201
    plan = response.json()
    food_ids_used = {item["food_id"] for item in plan["items"]}
    peanut_foods = {str(f.id) for f in db_session.query(Food).all() if "peanut" in f.allergens}
    assert food_ids_used.isdisjoint(peanut_foods)


def test_every_meal_slot_has_at_least_one_item(client, db_session):
    from app.models.doctor import Doctor
    from app.models.patient import Patient
    from app.models.user import User

    doctor_data = register_user(client, "doc_meals@test.com", "doctor")
    register_user(client, "pat_meals@test.com", "patient")

    doctor_user = db_session.query(User).filter(User.email == "doc_meals@test.com").first()
    doctor = db_session.query(Doctor).filter(Doctor.user_id == doctor_user.id).first()
    patient_user = db_session.query(User).filter(User.email == "pat_meals@test.com").first()
    patient = db_session.query(Patient).filter(Patient.user_id == patient_user.id).first()
    patient.doctor_id = doctor.id
    db_session.commit()

    rec_payload = {
        "patient_id": str(patient.id), "calorie_target": 2000, "protein_min_g": 70,
        "carb_min_g": 150, "carb_max_g": 280, "fat_min_g": 30, "fat_max_g": 80,
        "fiber_min_g": 25, "sodium_max_mg": 2200, "sugar_max_g": 45,
        "dietary_pattern": "omnivore", "allergies": [], "food_restrictions": [],
    }
    client.post("/api/doctor-recommendations", json=rec_payload, headers=auth_header(doctor_data["access_token"]))
    response = client.post("/api/diet/generate", json={"patient_id": str(patient.id), "days": 1},
                            headers=auth_header(doctor_data["access_token"]))
    assert response.status_code == 201
    plan = response.json()

    meals_present = {item["meal_type"] for item in plan["items"]}
    assert {"breakfast", "lunch", "dinner", "snack"}.issubset(meals_present), (
        "Every meal slot the solver used to satisfy its coverage constraint must actually appear "
        f"in the displayed plan; got meals: {meals_present}"
    )


def test_doctor_macro_ranges_are_hard_constraints(client, db_session):
    from app.models.doctor import Doctor
    from app.models.patient import Patient
    from app.models.user import User

    doctor_data = register_user(client, "doc_hard@test.com", "doctor")
    register_user(client, "pat_hard@test.com", "patient")

    doctor_user = db_session.query(User).filter(User.email == "doc_hard@test.com").first()
    doctor = db_session.query(Doctor).filter(Doctor.user_id == doctor_user.id).first()
    patient_user = db_session.query(User).filter(User.email == "pat_hard@test.com").first()
    patient = db_session.query(Patient).filter(Patient.user_id == patient_user.id).first()
    patient.doctor_id = doctor.id
    db_session.commit()

    rec_payload = {
        "patient_id": str(patient.id), "calorie_target": 1900, "protein_min_g": 65,
        "carb_min_g": 160, "carb_max_g": 260, "fat_min_g": 35, "fat_max_g": 70,
        "fiber_min_g": 22, "sodium_max_mg": 2100, "sugar_max_g": 42,
        "dietary_pattern": "omnivore", "allergies": [], "food_restrictions": [],
    }
    client.post("/api/doctor-recommendations", json=rec_payload, headers=auth_header(doctor_data["access_token"]))
    response = client.post("/api/diet/generate", json={"patient_id": str(patient.id), "days": 1},
                            headers=auth_header(doctor_data["access_token"]))
    assert response.status_code == 201
    plan = response.json()

    assert plan["total_protein_g"] >= 65 * 0.999
    assert 160 * 0.999 <= plan["total_carbs_g"] <= 260 * 1.001
    assert 35 * 0.999 <= plan["total_fat_g"] <= 70 * 1.001
    assert plan["total_fiber_g"] >= 22 * 0.999
    assert plan["total_sodium_mg"] <= 2100 * 1.001

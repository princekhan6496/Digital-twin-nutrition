import os
import random
from datetime import date, timedelta
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.user import User
from app.models.doctor import Doctor
from app.models.patient import Patient, PatientProfile
from app.models.recommendation import DoctorRecommendation
from app.models.logs import WeightLog, ActivityLog, FoodLog
from app.models.nutrition import Food
from app.models.ml import ModelVersion
from app.nutrition.importer import import_csv
from app.digital_twin.service import DigitalTwinService
from app.optimization.generator import DietPlanGenerator, InfeasibleDietError
from app.services.simulation_service import SimulationService
from app.services import diet_service
from app.ml.train import train_weight_model

CSV_PATH = "/app/data/nutrition/foods_synthetic_demo.csv" if os.path.exists("/app/data/nutrition/foods_synthetic_demo.csv") else os.path.join(os.path.dirname(__file__), "..", "..", "data", "nutrition", "foods_synthetic_demo.csv")


def ensure_model(db):
    existing = db.query(ModelVersion).filter(ModelVersion.is_active.is_(True)).first()
    if existing:
        return
    result = train_weight_model()
    db.add(ModelVersion(**result))
    db.commit()


def create_user(db, email, password, full_name, role):
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        return existing
    user = User(email=email, hashed_password=hash_password(password), full_name=full_name, role=role)
    db.add(user)
    db.flush()
    return user


def seed_patient_history(db, patient, base_weight, days=45):
    today = date.today()
    weight = base_weight
    for i in range(days, 0, -1):
        log_date = today - timedelta(days=i)
        weight += random.uniform(-0.15, 0.1)
        db.add(WeightLog(patient_id=patient.id, log_date=log_date, weight_kg=round(weight, 1)))
        db.add(ActivityLog(patient_id=patient.id, log_date=log_date, activity_minutes=random.randint(10, 60),
                            activity_type=random.choice(["walking", "cycling", "yoga", "gym"]),
                            calories_burned=random.uniform(80, 400)))
    db.commit()

    foods = db.query(Food).all()
    for i in range(14, 0, -1):
        log_date = today - timedelta(days=i)
        for meal in ["breakfast", "lunch", "dinner", "snack"]:
            candidates = [f for f in foods if f.meal_type in (meal, "any")]
            if candidates:
                food = random.choice(candidates)
                db.add(FoodLog(patient_id=patient.id, food_id=food.id, log_date=log_date, meal_type=meal,
                                servings=round(random.uniform(0.5, 1.5), 1)))
    db.commit()


def run():
    db = SessionLocal()
    try:
        imported = import_csv(db, os.path.abspath(CSV_PATH))
        print(f"Imported {imported} foods")
        ensure_model(db)

        create_user(db, "admin@digitaltwin.demo", "AdminPass123", "System Administrator", "admin")

        doctor1_user = create_user(db, "dr.sharma@digitaltwin.demo", "DoctorPass123", "Dr. Anjali Sharma", "doctor")
        doctor2_user = create_user(db, "dr.rao@digitaltwin.demo", "DoctorPass123", "Dr. Vikram Rao", "doctor")
        db.flush()

        doctor1 = db.query(Doctor).filter(Doctor.user_id == doctor1_user.id).first()
        if not doctor1:
            doctor1 = Doctor(user_id=doctor1_user.id, specialization="Clinical Nutrition", license_number="MCI-10234")
            db.add(doctor1)
        doctor2 = db.query(Doctor).filter(Doctor.user_id == doctor2_user.id).first()
        if not doctor2:
            doctor2 = Doctor(user_id=doctor2_user.id, specialization="Endocrinology & Nutrition", license_number="MCI-58210")
            db.add(doctor2)
        db.commit()
        db.refresh(doctor1)
        db.refresh(doctor2)

        patients_data = [
            ("priya.patient@digitaltwin.demo", "Priya Verma", "female", 160, date(1990, 4, 12), doctor1.id, "vegetarian", ["peanut"], 68),
            ("rahul.patient@digitaltwin.demo", "Rahul Mehta", "male", 175, date(1985, 9, 3), doctor1.id, "omnivore", [], 92),
            ("sana.patient@digitaltwin.demo", "Sana Khan", "female", 165, date(1995, 1, 20), doctor2.id, "vegan", ["dairy"], 74),
            ("arjun.patient@digitaltwin.demo", "Arjun Nair", "male", 180, date(1978, 6, 30), doctor2.id, "omnivore", ["gluten"], 98),
            ("meera.patient@digitaltwin.demo", "Meera Iyer", "female", 158, date(2000, 11, 5), doctor1.id, "vegetarian", [], 60),
        ]

        created_patients = []
        for email, name, sex, height, dob, doctor_id, pattern, allergies, weight in patients_data:
            user = create_user(db, email, "PatientPass123", name, "patient")
            db.flush()
            patient = db.query(Patient).filter(Patient.user_id == user.id).first()
            if not patient:
                patient = Patient(user_id=user.id, doctor_id=doctor_id, date_of_birth=dob, sex=sex, height_cm=height)
                db.add(patient)
                db.flush()
                db.add(PatientProfile(patient_id=patient.id, dietary_pattern=pattern, allergies=allergies,
                                       activity_level=random.choice(["light", "moderate", "active"])))
                db.commit()
            db.refresh(patient)
            created_patients.append((patient, weight, doctor_id, pattern, allergies))

        db.commit()

        for patient, base_weight, doctor_id, pattern, allergies in created_patients:
            already_seeded = db.query(WeightLog).filter(WeightLog.patient_id == patient.id).first() is not None
            if already_seeded:
                continue

            seed_patient_history(db, patient, base_weight)

            recommendation = db.query(DoctorRecommendation).filter(DoctorRecommendation.patient_id == patient.id).first()
            if not recommendation:
                recommendation = DoctorRecommendation(
                    patient_id=patient.id, doctor_id=doctor_id,
                    calorie_target=1800 if patient.sex == "female" else 2200,
                    protein_min_g=70, carb_min_g=150, carb_max_g=280, fat_min_g=30, fat_max_g=80,
                    fiber_min_g=25, sodium_max_mg=2000, sugar_max_g=40, dietary_pattern=pattern,
                    allergies=allergies, food_restrictions=[], avoid_sugary_drinks=True,
                    notes="Initial nutrition plan following routine consultation.",
                )
                db.add(recommendation)
                db.commit()
                db.refresh(recommendation)

            DigitalTwinService(db).create_or_update_state(patient, "Initial digital twin created during seeding")

            profile = db.query(PatientProfile).filter(PatientProfile.patient_id == patient.id).first()
            try:
                plan = DietPlanGenerator(db).generate(
                    patient_id=patient.id, recommendation=recommendation, allergies=profile.allergies,
                    food_restrictions=profile.food_restrictions, liked_ids=profile.liked_food_ids,
                    disliked_ids=profile.disliked_food_ids, days=1,
                )
                if random.random() > 0.4:
                    diet_service.approve(db, plan, doctor_id, "Approved after review, looks balanced.")
            except InfeasibleDietError as exc:
                print(f"Seed diet generation infeasible for {patient.id}: {exc}")

            twin = DigitalTwinService(db).get_current(patient.id)
            try:
                SimulationService(db).run_simulation(patient, twin, "Increased activity", 0, 20, 85, 30)
            except RuntimeError:
                pass

        print("Seed complete")
    finally:
        db.close()


if __name__ == "__main__":
    run()

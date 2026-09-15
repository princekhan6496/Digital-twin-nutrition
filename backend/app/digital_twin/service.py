import uuid
from datetime import date, timedelta
from sqlalchemy.orm import Session
from app.models.patient import Patient
from app.models.logs import FoodLog, WeightLog, ActivityLog
from app.models.nutrition import Food
from app.models.recommendation import DoctorRecommendation
from app.models.digital_twin import DigitalTwinState
from app.models.ml import Prediction
from app.repositories import digital_twin_repo, patient_repo
from app.digital_twin.metrics import calculate_age, calculate_bmi, calculate_bmr, calculate_tdee, calculate_adherence

PREDICTION_RECONCILE_TOLERANCE_DAYS = 2


class DigitalTwinService:
    def __init__(self, db: Session):
        self.db = db

    def _latest_weight_record(self, patient_id: uuid.UUID) -> WeightLog | None:
        return (
            self.db.query(WeightLog)
            .filter(WeightLog.patient_id == patient_id)
            .order_by(WeightLog.log_date.desc())
            .first()
        )

    def _weekly_food_avg(self, patient_id: uuid.UUID):
        since = date.today() - timedelta(days=7)
        rows = (
            self.db.query(FoodLog, Food)
            .join(Food, FoodLog.food_id == Food.id)
            .filter(FoodLog.patient_id == patient_id, FoodLog.log_date >= since)
            .all()
        )
        days = max(len({r.FoodLog.log_date for r in rows}), 1)
        total_cal = sum(r.Food.calories * r.FoodLog.servings for r in rows)
        total_protein = sum(r.Food.protein_g * r.FoodLog.servings for r in rows)
        return round(total_cal / days, 1), round(total_protein / days, 1)

    def _weekly_activity_avg(self, patient_id: uuid.UUID) -> float:
        since = date.today() - timedelta(days=7)
        rows = (
            self.db.query(ActivityLog)
            .filter(ActivityLog.patient_id == patient_id, ActivityLog.log_date >= since)
            .all()
        )
        days = max(len({r.log_date for r in rows}), 1)
        return round(sum(r.activity_minutes for r in rows) / days, 1)

    def _reconcile_predictions(self, patient_id: uuid.UUID, observed_weight: float, observed_date: date) -> list[dict]:
        """Closes the feedback loop: any earlier prediction whose target date (created_at +
        horizon_days) falls near this new observation gets its actual_weight_kg filled in, and the
        resulting error is surfaced so the twin/analytics reflect real forecast accuracy rather than
        an untested prediction sitting unresolved forever."""
        unresolved = (
            self.db.query(Prediction)
            .filter(Prediction.patient_id == patient_id, Prediction.actual_weight_kg.is_(None))
            .all()
        )
        reconciled = []
        for prediction in unresolved:
            target_date = prediction.created_at.date() + timedelta(days=prediction.horizon_days)
            if abs((target_date - observed_date).days) <= PREDICTION_RECONCILE_TOLERANCE_DAYS:
                prediction.actual_weight_kg = observed_weight
                self.db.add(prediction)
                reconciled.append({
                    "prediction_id": str(prediction.id),
                    "predicted_weight_kg": prediction.predicted_weight_kg,
                    "actual_weight_kg": observed_weight,
                    "error_kg": round(abs(prediction.predicted_weight_kg - observed_weight), 2),
                })
        if reconciled:
            self.db.commit()
        return reconciled

    def create_or_update_state(self, patient: Patient, change_reason: str) -> DigitalTwinState:
        profile = patient_repo.get_profile(self.db, patient.id)
        activity_level = profile.activity_level if profile else "moderate"

        weight_record = self._latest_weight_record(patient.id)
        weight = weight_record.weight_kg if weight_record else round((patient.height_cm / 100) ** 2 * 22, 1)
        age = calculate_age(patient.date_of_birth)
        bmi = calculate_bmi(weight, patient.height_cm)
        bmr = calculate_bmr(weight, patient.height_cm, age, patient.sex)
        tdee = calculate_tdee(bmr, activity_level)
        avg_cal, avg_protein = self._weekly_food_avg(patient.id)
        avg_activity = self._weekly_activity_avg(patient.id)

        recommendation = (
            self.db.query(DoctorRecommendation)
            .filter(DoctorRecommendation.patient_id == patient.id, DoctorRecommendation.is_active.is_(True))
            .order_by(DoctorRecommendation.created_at.desc())
            .first()
        )
        target_calories = recommendation.calorie_target if recommendation else tdee
        adherence = calculate_adherence(avg_cal, target_calories) if avg_cal > 0 else 0.0

        current = digital_twin_repo.get_current(self.db, patient.id)
        predicted_state = current.predicted_state if current else {}

        reconciled = (
            self._reconcile_predictions(patient.id, weight, weight_record.log_date) if weight_record else []
        )
        actual_observation = {"weight_kg": weight, "avg_daily_calories_7d": avg_cal}
        if reconciled:
            actual_observation["prediction_reconciliation"] = reconciled

        targets = {
            "calorie_target": target_calories,
            "protein_min_g": recommendation.protein_min_g if recommendation else 60,
            "fiber_min_g": recommendation.fiber_min_g if recommendation else 25,
            "sodium_max_mg": recommendation.sodium_max_mg if recommendation else 2300,
        }

        return digital_twin_repo.create_state(
            self.db,
            patient_id=patient.id,
            weight_kg=weight,
            bmi=bmi,
            bmr_kcal=bmr,
            tdee_kcal=tdee,
            avg_daily_calories_7d=avg_cal,
            avg_daily_protein_7d=avg_protein,
            avg_activity_minutes_7d=avg_activity,
            adherence_score_7d=adherence,
            nutritional_targets=targets,
            predicted_state=predicted_state,
            actual_observation=actual_observation,
            change_reason=change_reason,
        )

    def get_history(self, patient_id: uuid.UUID):
        return digital_twin_repo.get_history(self.db, patient_id)

    def get_current(self, patient_id: uuid.UUID):
        return digital_twin_repo.get_current(self.db, patient_id)

    def attach_prediction(self, patient_id: uuid.UUID, predicted_state: dict):
        current = digital_twin_repo.get_current(self.db, patient_id)
        if current:
            current.predicted_state = predicted_state
            self.db.add(current)
            self.db.commit()

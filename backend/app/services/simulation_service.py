import joblib
import numpy as np
from sqlalchemy.orm import Session
from app.models.patient import Patient
from app.models.digital_twin import DigitalTwinState
from app.models.simulation import SimulationRun
from app.models.ml import ModelVersion
from app.digital_twin.metrics import calculate_age, calculate_bmr
from app.ml.synthetic import FEATURE_COLUMNS

CHECKPOINTS = [7, 14, 30, 60, 90]


class SimulationService:
    def __init__(self, db: Session):
        self.db = db

    def _load_model(self):
        model_row = (
            self.db.query(ModelVersion)
            .filter(ModelVersion.name == "weight_trajectory_predictor", ModelVersion.is_active.is_(True))
            .order_by(ModelVersion.created_at.desc())
            .first()
        )
        if not model_row:
            raise RuntimeError("No active prediction model available")
        artifact = joblib.load(model_row.artifact_path)
        return artifact["model"]

    def _trajectory(self, model, patient: Patient, start_weight: float, calories: float,
                     activity_minutes: float, adherence: float, horizon: int) -> list[dict]:
        """Chains sequential predictions: each checkpoint's predicted weight (and the BMR derived
        from it) becomes the starting point for the next segment, rather than re-predicting every
        checkpoint independently from the patient's current weight."""
        age = calculate_age(patient.date_of_birth)
        sex_male = 1 if patient.sex == "male" else 0
        checkpoints = sorted(set([d for d in CHECKPOINTS if d <= horizon] + [horizon]))

        points = [{"day": 0, "predicted_weight_kg": round(start_weight, 2)}]
        current_weight = start_weight
        previous_day = 0
        for day in checkpoints:
            if day == 0:
                continue
            segment_days = day - previous_day
            bmr = calculate_bmr(current_weight, patient.height_cm, age, "male" if sex_male else "female")
            features = {
                "current_weight_kg": current_weight, "age": age, "height_cm": patient.height_cm,
                "sex_male": sex_male, "avg_daily_calories_7d": calories, "avg_daily_protein_7d": 60,
                "avg_activity_minutes_7d": activity_minutes, "adherence_score_7d": adherence,
                "bmr_kcal": bmr, "horizon_days": segment_days,
            }
            x = np.array([[features[c] for c in FEATURE_COLUMNS]])
            current_weight = float(model.predict(x)[0])
            points.append({"day": day, "predicted_weight_kg": round(current_weight, 2)})
            previous_day = day
        return points

    def run_simulation(self, patient: Patient, twin: DigitalTwinState, scenario_name: str,
                        calorie_delta_pct: float, activity_delta_pct: float, adherence_target_pct: float,
                        horizon_days: int) -> SimulationRun:
        model = self._load_model()
        baseline_calories = twin.avg_daily_calories_7d or twin.tdee_kcal
        baseline_activity = twin.avg_activity_minutes_7d
        baseline_adherence = twin.adherence_score_7d or 70

        baseline = self._trajectory(model, patient, twin.weight_kg, baseline_calories, baseline_activity, baseline_adherence, horizon_days)
        scenario_calories = baseline_calories * (1 + calorie_delta_pct / 100)
        scenario_activity = baseline_activity * (1 + activity_delta_pct / 100)
        scenario = self._trajectory(model, patient, twin.weight_kg, scenario_calories, scenario_activity, adherence_target_pct, horizon_days)

        final_baseline = baseline[-1]["predicted_weight_kg"]
        final_scenario = scenario[-1]["predicted_weight_kg"]
        summary = {
            "baseline_final_weight_kg": final_baseline,
            "scenario_final_weight_kg": final_scenario,
            "weight_difference_kg": round(final_scenario - final_baseline, 2),
            "scenario_calories": round(scenario_calories, 1),
            "scenario_activity_minutes": round(scenario_activity, 1),
            "assumed_adherence_pct": adherence_target_pct,
            "disclaimer": "Model-based estimate, not a guaranteed clinical outcome",
        }

        run = SimulationRun(
            patient_id=patient.id, scenario_name=scenario_name,
            scenario_params={"calorie_delta_pct": calorie_delta_pct, "activity_delta_pct": activity_delta_pct,
                              "adherence_target_pct": adherence_target_pct, "horizon_days": horizon_days},
            baseline_trajectory=baseline, scenario_trajectory=scenario, summary=summary,
        )
        self.db.add(run)
        self.db.commit()
        self.db.refresh(run)
        return run

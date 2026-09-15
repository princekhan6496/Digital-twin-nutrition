import joblib
import numpy as np
from sqlalchemy.orm import Session
from app.models.ml import ModelVersion, Prediction
from app.models.digital_twin import DigitalTwinState
from app.models.patient import Patient
from app.digital_twin.metrics import calculate_age
from app.ml.synthetic import FEATURE_COLUMNS


class WeightPredictor:
    def __init__(self, db: Session):
        self.db = db

    def _active_model(self) -> ModelVersion:
        model_row = (
            self.db.query(ModelVersion)
            .filter(ModelVersion.name == "weight_trajectory_predictor", ModelVersion.is_active.is_(True))
            .order_by(ModelVersion.created_at.desc())
            .first()
        )
        if not model_row:
            raise RuntimeError("No active weight prediction model found. Run training/seed first.")
        return model_row

    def predict(self, patient: Patient, twin: DigitalTwinState, horizon_days: int) -> Prediction:
        model_row = self._active_model()
        artifact = joblib.load(model_row.artifact_path)
        model = artifact["model"]
        residual_std = artifact["residual_std"]

        features = {
            "current_weight_kg": twin.weight_kg,
            "age": calculate_age(patient.date_of_birth),
            "height_cm": patient.height_cm,
            "sex_male": 1 if patient.sex == "male" else 0,
            "avg_daily_calories_7d": twin.avg_daily_calories_7d or twin.tdee_kcal,
            "avg_daily_protein_7d": twin.avg_daily_protein_7d or 60,
            "avg_activity_minutes_7d": twin.avg_activity_minutes_7d,
            "adherence_score_7d": twin.adherence_score_7d or 70,
            "bmr_kcal": twin.bmr_kcal,
            "horizon_days": horizon_days,
        }
        x = np.array([[features[c] for c in FEATURE_COLUMNS]])
        predicted = float(model.predict(x)[0])
        margin = 1.96 * residual_std
        prediction = Prediction(
            patient_id=patient.id,
            model_version_id=model_row.id,
            horizon_days=horizon_days,
            predicted_weight_kg=round(predicted, 2),
            lower_bound_kg=round(predicted - margin, 2),
            upper_bound_kg=round(predicted + margin, 2),
            input_features=features,
        )
        self.db.add(prediction)
        self.db.commit()
        self.db.refresh(prediction)
        return prediction

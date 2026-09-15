import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.models.ml import Prediction, ModelVersion
from app.schemas.ml import PredictionRequest, PredictionOut
from app.services import access_service
from app.digital_twin.service import DigitalTwinService
from app.ml.predict import WeightPredictor

router = APIRouter(prefix="/api/predictions", tags=["predictions"])


@router.post("/weight", response_model=PredictionOut)
def predict_weight(payload: PredictionRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    patient = access_service.authorize_patient_access(db, user, payload.patient_id)
    twin = DigitalTwinService(db).get_current(payload.patient_id)
    if not twin:
        twin = DigitalTwinService(db).create_or_update_state(patient, "Initial digital twin created")
    prediction = WeightPredictor(db).predict(patient, twin, payload.horizon_days)
    model_version = db.get(ModelVersion, prediction.model_version_id)
    DigitalTwinService(db).attach_prediction(patient.id, {
        "predicted_weight_kg": prediction.predicted_weight_kg, "horizon_days": prediction.horizon_days,
    })
    return PredictionOut(
        id=prediction.id, patient_id=prediction.patient_id, horizon_days=prediction.horizon_days,
        predicted_weight_kg=prediction.predicted_weight_kg, lower_bound_kg=prediction.lower_bound_kg,
        upper_bound_kg=prediction.upper_bound_kg, model_version=model_version.version, created_at=prediction.created_at,
    )


@router.get("/{patient_id}/history", response_model=list[PredictionOut])
def prediction_history(patient_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    access_service.authorize_patient_access(db, user, patient_id)
    predictions = db.query(Prediction).filter(Prediction.patient_id == patient_id).order_by(Prediction.created_at.desc()).limit(20).all()
    results = []
    for p in predictions:
        model_version = db.get(ModelVersion, p.model_version_id)
        results.append(PredictionOut(
            id=p.id, patient_id=p.patient_id, horizon_days=p.horizon_days, predicted_weight_kg=p.predicted_weight_kg,
            lower_bound_kg=p.lower_bound_kg, upper_bound_kg=p.upper_bound_kg, model_version=model_version.version,
            created_at=p.created_at,
        ))
    return results

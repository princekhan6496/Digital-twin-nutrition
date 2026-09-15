import uuid
from sqlalchemy.orm import Session
from app.repositories import nutrition_repo, diet_repo
from app.digital_twin.service import DigitalTwinService
from app.models.ml import Prediction


def patient_analytics(db: Session, patient_id: uuid.UUID) -> dict:
    weight_logs = nutrition_repo.weight_history(db, patient_id)
    activity_logs = nutrition_repo.activity_history(db, patient_id)
    twin_history = DigitalTwinService(db).get_history(patient_id)
    plans = diet_repo.all_plans_for_patient(db, patient_id)
    predictions = (
        db.query(Prediction)
        .filter(Prediction.patient_id == patient_id)
        .order_by(Prediction.created_at.desc())
        .limit(10)
        .all()
    )

    predicted_vs_actual = []
    for p in predictions:
        if p.actual_weight_kg is not None:
            predicted_vs_actual.append({
                "created_at": p.created_at.isoformat(), "predicted": p.predicted_weight_kg,
                "actual": p.actual_weight_kg, "error": round(abs(p.predicted_weight_kg - p.actual_weight_kg), 2),
            })

    return {
        "weight_trend": [{"date": w.log_date.isoformat(), "weight_kg": w.weight_kg} for w in weight_logs],
        "activity_trend": [{"date": a.log_date.isoformat(), "minutes": a.activity_minutes} for a in activity_logs],
        "adherence_trend": [{"date": t.created_at.isoformat(), "adherence": t.adherence_score_7d} for t in reversed(twin_history)],
        "plan_scores": [{"date": p.created_at.isoformat(), "status": p.status, "overall_score": p.overall_score} for p in plans],
        "predicted_vs_actual": predicted_vs_actual,
        "total_plans": len(plans),
        "approved_plans": len([p for p in plans if p.status == "APPROVED"]),
    }

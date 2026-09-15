import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user, require_roles
from app.models.user import User
from app.models.recommendation import DoctorRecommendation
from app.repositories import patient_repo
from app.services import access_service, analytics_service, evaluation_service

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/{patient_id}")
def get_analytics(patient_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    access_service.authorize_patient_access(db, user, patient_id)
    return analytics_service.patient_analytics(db, patient_id)


@router.get("/{patient_id}/evaluation")
def get_evaluation(patient_id: uuid.UUID, user: User = Depends(require_roles("doctor", "admin")), db: Session = Depends(get_db)):
    access_service.authorize_patient_access(db, user, patient_id)
    recommendation = (
        db.query(DoctorRecommendation)
        .filter(DoctorRecommendation.patient_id == patient_id, DoctorRecommendation.is_active.is_(True))
        .order_by(DoctorRecommendation.created_at.desc())
        .first()
    )
    if not recommendation:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "No active recommendation to evaluate against")
    profile = patient_repo.get_profile(db, patient_id)
    return evaluation_service.run_evaluation(
        db, recommendation, profile.liked_food_ids if profile else [],
        profile.disliked_food_ids if profile else [], [],
    )

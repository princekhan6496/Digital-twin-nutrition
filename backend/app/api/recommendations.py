import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import require_roles, get_current_user
from app.models.user import User
from app.models.recommendation import DoctorRecommendation
from app.repositories import doctor_repo
from app.schemas.recommendation import RecommendationCreate, RecommendationOut
from app.services import access_service, audit_service
from app.digital_twin.service import DigitalTwinService

router = APIRouter(prefix="/api/doctor-recommendations", tags=["recommendations"])


@router.post("", response_model=RecommendationOut, status_code=status.HTTP_201_CREATED)
def create_recommendation(payload: RecommendationCreate, user: User = Depends(require_roles("doctor")),
                           db: Session = Depends(get_db)):
    patient = access_service.authorize_patient_access(db, user, payload.patient_id)
    doctor = doctor_repo.get_doctor_by_user(db, user.id)

    db.query(DoctorRecommendation).filter(
        DoctorRecommendation.patient_id == payload.patient_id, DoctorRecommendation.is_active.is_(True)
    ).update({"is_active": False})

    recommendation = DoctorRecommendation(doctor_id=doctor.id, **payload.model_dump())
    db.add(recommendation)
    db.commit()
    db.refresh(recommendation)

    DigitalTwinService(db).create_or_update_state(patient, "New doctor recommendation issued")
    audit_service.log_action(db, user.id, "create_recommendation", "doctor_recommendation", str(recommendation.id))
    return recommendation


@router.get("/{recommendation_id}", response_model=RecommendationOut)
def get_recommendation(recommendation_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    recommendation = db.get(DoctorRecommendation, recommendation_id)
    if not recommendation:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Recommendation not found")
    access_service.authorize_patient_access(db, user, recommendation.patient_id)
    return recommendation


@router.get("/patient/{patient_id}", response_model=list[RecommendationOut])
def list_for_patient(patient_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    access_service.authorize_patient_access(db, user, patient_id)
    return (
        db.query(DoctorRecommendation)
        .filter(DoctorRecommendation.patient_id == patient_id)
        .order_by(DoctorRecommendation.created_at.desc())
        .all()
    )

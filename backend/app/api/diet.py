import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user, require_roles
from app.models.user import User
from app.repositories import diet_repo, doctor_repo, patient_repo
from app.schemas.diet import GenerateDietRequest, DietPlanOut, DietDecisionRequest, DietModifyRequest
from app.services import access_service, diet_service, audit_service

router = APIRouter(prefix="/api/diet", tags=["diet"])


@router.post("/generate", response_model=DietPlanOut, status_code=status.HTTP_201_CREATED)
def generate_diet(payload: GenerateDietRequest, user: User = Depends(require_roles("doctor", "admin")),
                   db: Session = Depends(get_db)):
    access_service.authorize_patient_access(db, user, payload.patient_id)
    plan = diet_service.generate_for_patient(db, payload.patient_id, payload.days)
    audit_service.log_action(db, user.id, "generate_diet_plan", "diet_plan", str(plan.id))
    return diet_service.serialize_plan(db, plan)


@router.get("/{patient_id}/current", response_model=DietPlanOut)
def current_diet(patient_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    access_service.authorize_patient_access(db, user, patient_id)
    plan = diet_repo.current_plan_for_patient(db, patient_id)
    if not plan:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No approved diet plan found for this patient")
    return diet_service.serialize_plan(db, plan)


@router.get("/{patient_id}/all", response_model=list[DietPlanOut])
def all_diets(patient_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    access_service.authorize_patient_access(db, user, patient_id)
    plans = diet_repo.all_plans_for_patient(db, patient_id)
    return [diet_service.serialize_plan(db, p) for p in plans]


@router.get("/pending/review", response_model=list[DietPlanOut])
def pending_review(user: User = Depends(require_roles("doctor")), db: Session = Depends(get_db)):
    doctor = doctor_repo.get_doctor_by_user(db, user.id)
    patients = patient_repo.list_patients_for_doctor(db, doctor.id)
    plans = diet_repo.pending_plans_for_doctor(db, [p.id for p in patients])
    return [diet_service.serialize_plan(db, p) for p in plans]


def _get_plan_authorized(db: Session, user: User, plan_id: uuid.UUID):
    plan = diet_repo.get_plan(db, plan_id)
    if not plan:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Diet plan not found")
    access_service.authorize_patient_access(db, user, plan.patient_id)
    return plan


@router.post("/{plan_id}/approve", response_model=DietPlanOut)
def approve_plan(plan_id: uuid.UUID, payload: DietDecisionRequest,
                  user: User = Depends(require_roles("doctor")), db: Session = Depends(get_db)):
    plan = _get_plan_authorized(db, user, plan_id)
    doctor = doctor_repo.get_doctor_by_user(db, user.id)
    plan = diet_service.approve(db, plan, doctor.id, payload.doctor_note)
    audit_service.log_action(db, user.id, "approve_diet_plan", "diet_plan", str(plan_id))
    return diet_service.serialize_plan(db, plan)


@router.post("/{plan_id}/reject", response_model=DietPlanOut)
def reject_plan(plan_id: uuid.UUID, payload: DietDecisionRequest,
                 user: User = Depends(require_roles("doctor")), db: Session = Depends(get_db)):
    plan = _get_plan_authorized(db, user, plan_id)
    doctor = doctor_repo.get_doctor_by_user(db, user.id)
    plan = diet_service.reject(db, plan, doctor.id, payload.doctor_note)
    audit_service.log_action(db, user.id, "reject_diet_plan", "diet_plan", str(plan_id))
    return diet_service.serialize_plan(db, plan)


@router.post("/{plan_id}/modify", response_model=DietPlanOut)
def modify_plan(plan_id: uuid.UUID, payload: DietModifyRequest,
                 user: User = Depends(require_roles("doctor")), db: Session = Depends(get_db)):
    plan = _get_plan_authorized(db, user, plan_id)
    doctor = doctor_repo.get_doctor_by_user(db, user.id)
    plan = diet_service.modify(db, plan, doctor.id, payload.doctor_note, payload.item_ids_to_remove)
    audit_service.log_action(db, user.id, "modify_diet_plan", "diet_plan", str(plan_id))
    return diet_service.serialize_plan(db, plan)

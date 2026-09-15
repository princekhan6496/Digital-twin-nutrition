import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.repositories import nutrition_repo
from app.schemas.logs import FoodLogCreate, WeightLogCreate, ActivityLogCreate
from app.services import access_service
from app.digital_twin.service import DigitalTwinService

router = APIRouter(prefix="/api", tags=["logs"])


@router.post("/food-log", status_code=status.HTTP_201_CREATED)
def log_food(payload: FoodLogCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    access_service.authorize_patient_access(db, user, payload.patient_id)
    food = nutrition_repo.get_food(db, payload.food_id)
    if not food:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Food not found")
    log = nutrition_repo.add_food_log(db, **payload.model_dump())
    return {"id": log.id, "logged": True}


@router.post("/weight-log", status_code=status.HTTP_201_CREATED)
def log_weight(payload: WeightLogCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    patient = access_service.authorize_patient_access(db, user, payload.patient_id)
    log = nutrition_repo.add_weight_log(db, **payload.model_dump())
    DigitalTwinService(db).create_or_update_state(patient, "New weight logged")
    return {"id": log.id, "logged": True}


@router.post("/activity-log", status_code=status.HTTP_201_CREATED)
def log_activity(payload: ActivityLogCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    patient = access_service.authorize_patient_access(db, user, payload.patient_id)
    log = nutrition_repo.add_activity_log(db, **payload.model_dump())
    DigitalTwinService(db).create_or_update_state(patient, "New activity logged")
    return {"id": log.id, "logged": True}


@router.get("/food-log/{patient_id}")
def get_food_logs(patient_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    access_service.authorize_patient_access(db, user, patient_id)
    rows = nutrition_repo.food_log_history(db, patient_id)
    return [
        {"id": log.id, "log_date": log.log_date, "meal_type": log.meal_type, "servings": log.servings,
         "food_name": food.food_name, "calories": round(food.calories * log.servings, 1)}
        for log, food in rows
    ]


@router.get("/weight-log/{patient_id}")
def get_weight_logs(patient_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    access_service.authorize_patient_access(db, user, patient_id)
    return [{"log_date": w.log_date, "weight_kg": w.weight_kg} for w in nutrition_repo.weight_history(db, patient_id)]


@router.get("/activity-log/{patient_id}")
def get_activity_logs(patient_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    access_service.authorize_patient_access(db, user, patient_id)
    return [{"log_date": a.log_date, "activity_minutes": a.activity_minutes} for a in nutrition_repo.activity_history(db, patient_id)]

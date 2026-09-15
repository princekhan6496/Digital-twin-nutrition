import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.digital_twin import DigitalTwinStateOut
from app.services import access_service
from app.digital_twin.service import DigitalTwinService

router = APIRouter(prefix="/api/patients", tags=["digital-twin"])


@router.get("/{patient_id}/digital-twin", response_model=DigitalTwinStateOut)
def get_current_state(patient_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    patient = access_service.authorize_patient_access(db, user, patient_id)
    service = DigitalTwinService(db)
    state = service.get_current(patient_id)
    if not state:
        state = service.create_or_update_state(patient, "Initial digital twin created")
    return state


@router.get("/{patient_id}/digital-twin/history", response_model=list[DigitalTwinStateOut])
def get_history(patient_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    access_service.authorize_patient_access(db, user, patient_id)
    return DigitalTwinService(db).get_history(patient_id)


@router.post("/{patient_id}/digital-twin/refresh", response_model=DigitalTwinStateOut)
def refresh_state(patient_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    patient = access_service.authorize_patient_access(db, user, patient_id)
    return DigitalTwinService(db).create_or_update_state(patient, "Manual refresh triggered")

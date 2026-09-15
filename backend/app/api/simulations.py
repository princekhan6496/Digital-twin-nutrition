import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.models.simulation import SimulationRun
from app.schemas.ml import SimulationRequest, SimulationOut
from app.services import access_service
from app.services.simulation_service import SimulationService
from app.digital_twin.service import DigitalTwinService

router = APIRouter(prefix="/api/simulations", tags=["simulations"])


@router.post("", response_model=SimulationOut, status_code=status.HTTP_201_CREATED)
def create_simulation(payload: SimulationRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    patient = access_service.authorize_patient_access(db, user, payload.patient_id)
    twin = DigitalTwinService(db).get_current(payload.patient_id)
    if not twin:
        twin = DigitalTwinService(db).create_or_update_state(patient, "Initial digital twin created")
    run = SimulationService(db).run_simulation(
        patient, twin, payload.scenario_name, payload.calorie_delta_pct, payload.activity_delta_pct,
        payload.adherence_target_pct, payload.horizon_days,
    )
    return run


@router.get("/{simulation_id}", response_model=SimulationOut)
def get_simulation(simulation_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    run = db.get(SimulationRun, simulation_id)
    if not run:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Simulation not found")
    access_service.authorize_patient_access(db, user, run.patient_id)
    return run


@router.get("/patient/{patient_id}", response_model=list[SimulationOut])
def list_simulations(patient_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    access_service.authorize_patient_access(db, user, patient_id)
    return db.query(SimulationRun).filter(SimulationRun.patient_id == patient_id).order_by(SimulationRun.created_at.desc()).all()

import uuid
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.models.digital_twin import DigitalTwinState


def get_current(db: Session, patient_id: uuid.UUID) -> DigitalTwinState | None:
    return (
        db.query(DigitalTwinState)
        .filter(DigitalTwinState.patient_id == patient_id, DigitalTwinState.is_current.is_(True))
        .first()
    )


def get_history(db: Session, patient_id: uuid.UUID, limit: int = 100) -> list[DigitalTwinState]:
    return (
        db.query(DigitalTwinState)
        .filter(DigitalTwinState.patient_id == patient_id)
        .order_by(desc(DigitalTwinState.created_at))
        .limit(limit)
        .all()
    )


def create_state(db: Session, **kwargs) -> DigitalTwinState:
    existing = get_current(db, kwargs["patient_id"])
    if existing:
        existing.is_current = False
        db.add(existing)
    state = DigitalTwinState(is_current=True, **kwargs)
    db.add(state)
    db.commit()
    db.refresh(state)
    return state

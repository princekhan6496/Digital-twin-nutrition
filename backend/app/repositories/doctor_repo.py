import uuid
from sqlalchemy.orm import Session
from app.models.doctor import Doctor


def get_doctor_by_user(db: Session, user_id: uuid.UUID) -> Doctor | None:
    return db.query(Doctor).filter(Doctor.user_id == user_id).first()


def get_doctor(db: Session, doctor_id: uuid.UUID) -> Doctor | None:
    return db.get(Doctor, doctor_id)

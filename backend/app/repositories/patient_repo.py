import uuid
from sqlalchemy.orm import Session
from app.models.patient import Patient, PatientProfile


def get_patient(db: Session, patient_id: uuid.UUID) -> Patient | None:
    return db.get(Patient, patient_id)


def get_patient_by_user(db: Session, user_id: uuid.UUID) -> Patient | None:
    return db.query(Patient).filter(Patient.user_id == user_id).first()


def list_patients_for_doctor(db: Session, doctor_id: uuid.UUID) -> list[Patient]:
    return db.query(Patient).filter(Patient.doctor_id == doctor_id).all()


def list_all_patients(db: Session) -> list[Patient]:
    return db.query(Patient).all()


def get_profile(db: Session, patient_id: uuid.UUID) -> PatientProfile | None:
    return db.query(PatientProfile).filter(PatientProfile.patient_id == patient_id).first()

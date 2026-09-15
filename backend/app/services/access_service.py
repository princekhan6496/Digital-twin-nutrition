import uuid
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.patient import Patient
from app.repositories import patient_repo


def resolve_patient_for_user(db: Session, user: User) -> Patient:
    patient = patient_repo.get_patient_by_user(db, user.id)
    if not patient:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Patient record not found")
    return patient


def authorize_patient_access(db: Session, user: User, patient_id: uuid.UUID) -> Patient:
    patient = patient_repo.get_patient(db, patient_id)
    if not patient:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Patient not found")
    if user.role == "admin":
        return patient
    if user.role == "patient":
        if patient.user_id != user.id:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Cannot access another patient's data")
        return patient
    if user.role == "doctor":
        from app.repositories import doctor_repo
        doctor = doctor_repo.get_doctor_by_user(db, user.id)
        if not doctor or patient.doctor_id != doctor.id:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Not authorized for this patient")
        return patient
    raise HTTPException(status.HTTP_403_FORBIDDEN, "Unauthorized")

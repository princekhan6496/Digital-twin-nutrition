from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.doctor import Doctor
from app.models.patient import Patient, PatientProfile
from app.core.security import hash_password, verify_password, create_access_token
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, DoctorCreateRequest


def register(db: Session, payload: RegisterRequest) -> TokenResponse:
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")

    user = User(email=payload.email, hashed_password=hash_password(payload.password),
                full_name=payload.full_name, role=payload.role)
    db.add(user)
    db.flush()

    if payload.role == "doctor":
        db.add(Doctor(user_id=user.id))
    elif payload.role == "patient":
        patient = Patient(user_id=user.id, doctor_id=payload.doctor_id, date_of_birth=payload.date_of_birth,
                           sex=payload.sex or "unspecified", height_cm=payload.height_cm or 170.0)
        db.add(patient)
        db.flush()
        db.add(PatientProfile(patient_id=patient.id))

    db.commit()
    token = create_access_token(str(user.id), user.role)
    return TokenResponse(access_token=token, role=user.role, user_id=user.id, full_name=user.full_name)


def register_doctor(db: Session, payload: DoctorCreateRequest) -> TokenResponse:
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")

    user = User(email=payload.email, hashed_password=hash_password(payload.password),
                full_name=payload.full_name, role="doctor")
    db.add(user)
    db.flush()
    db.add(Doctor(user_id=user.id, specialization=payload.specialization, license_number=payload.license_number))
    db.commit()
    token = create_access_token(str(user.id), user.role)
    return TokenResponse(access_token=token, role=user.role, user_id=user.id, full_name=user.full_name)


def login(db: Session, payload: LoginRequest) -> TokenResponse:
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
    token = create_access_token(str(user.id), user.role)
    return TokenResponse(access_token=token, role=user.role, user_id=user.id, full_name=user.full_name)

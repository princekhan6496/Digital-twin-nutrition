import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user, require_roles
from app.models.user import User
from app.models.patient import Patient, PatientProfile
from app.repositories import patient_repo, doctor_repo
from app.schemas.patient import PatientOut, PatientProfileUpdate
from app.services import access_service, audit_service

router = APIRouter(prefix="/api/patients", tags=["patients"])


def _to_out(db: Session, patient: Patient) -> PatientOut:
    user = db.get(User, patient.user_id)
    profile = patient_repo.get_profile(db, patient.id)
    return PatientOut(
        id=patient.id, user_id=patient.user_id, doctor_id=patient.doctor_id, full_name=user.full_name,
        email=user.email, date_of_birth=patient.date_of_birth, sex=patient.sex, height_cm=patient.height_cm,
        profile=profile,
    )


@router.get("", response_model=list[PatientOut])
def list_patients(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.role == "admin":
        patients = patient_repo.list_all_patients(db)
    elif user.role == "doctor":
        doctor = doctor_repo.get_doctor_by_user(db, user.id)
        patients = patient_repo.list_patients_for_doctor(db, doctor.id) if doctor else []
    else:
        patient = access_service.resolve_patient_for_user(db, user)
        patients = [patient]
    return [_to_out(db, p) for p in patients]


@router.get("/{patient_id}", response_model=PatientOut)
def get_patient(patient_id: uuid.UUID, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    patient = access_service.authorize_patient_access(db, user, patient_id)
    return _to_out(db, patient)


@router.put("/{patient_id}/profile", response_model=PatientOut)
def update_profile(patient_id: uuid.UUID, payload: PatientProfileUpdate,
                    user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    patient = access_service.authorize_patient_access(db, user, patient_id)
    profile = patient_repo.get_profile(db, patient_id)
    if not profile:
        profile = PatientProfile(patient_id=patient_id)
        db.add(profile)
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(profile, field, value)
    db.commit()
    audit_service.log_action(db, user.id, "update_profile", "patient_profile", str(patient_id))
    return _to_out(db, patient)


@router.post("", response_model=PatientOut, status_code=status.HTTP_201_CREATED)
def create_patient_for_doctor(email: str, full_name: str, password: str,
                               user: User = Depends(require_roles("doctor")), db: Session = Depends(get_db)):
    from app.schemas.auth import RegisterRequest
    from app.services import auth_service
    doctor = doctor_repo.get_doctor_by_user(db, user.id)
    token = auth_service.register(db, RegisterRequest(email=email, password=password, full_name=full_name, role="patient", doctor_id=doctor.id))
    patient = patient_repo.get_patient_by_user(db, token.user_id)
    audit_service.log_action(db, user.id, "create_patient", "patient", str(patient.id))
    return _to_out(db, patient)

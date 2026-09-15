from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import require_roles
from app.models.user import User
from app.schemas.auth import PatientRegisterRequest, LoginRequest, TokenResponse, DoctorCreateRequest
from app.services import auth_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse)
def register(payload: PatientRegisterRequest, db: Session = Depends(get_db)):
    return auth_service.register(db, payload.to_internal())


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    return auth_service.login(db, payload)


@router.post("/doctors", response_model=TokenResponse, status_code=201)
def create_doctor(payload: DoctorCreateRequest, admin: User = Depends(require_roles("admin")),
                   db: Session = Depends(get_db)):
    return auth_service.register_doctor(db, payload)

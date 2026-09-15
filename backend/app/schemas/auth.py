import uuid
from datetime import date
from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str
    role: str = Field(pattern="^(patient|doctor|admin)$")
    date_of_birth: date | None = None
    sex: str | None = "unspecified"
    height_cm: float | None = 170.0
    doctor_id: uuid.UUID | None = None


class PatientRegisterRequest(BaseModel):
    """Public self-registration is restricted to the patient role. Doctor and admin accounts are
    created through controlled workflows (an existing doctor creates a patient; an existing admin
    creates a doctor; admins are provisioned only via the seed script)."""
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str
    date_of_birth: date | None = None
    sex: str | None = "unspecified"
    height_cm: float | None = 170.0

    def to_internal(self) -> RegisterRequest:
        return RegisterRequest(role="patient", **self.model_dump())


class DoctorCreateRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str
    specialization: str = "Clinical Nutrition"
    license_number: str = ""


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    user_id: uuid.UUID
    full_name: str


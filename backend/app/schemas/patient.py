import uuid
from datetime import date
from pydantic import BaseModel


class PatientProfileOut(BaseModel):
    dietary_pattern: str
    allergies: list[str]
    food_restrictions: list[str]
    liked_food_ids: list[str]
    disliked_food_ids: list[str]
    activity_level: str

    class Config:
        from_attributes = True


class PatientOut(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    doctor_id: uuid.UUID | None
    full_name: str
    email: str
    date_of_birth: date | None
    sex: str
    height_cm: float
    profile: PatientProfileOut | None = None

    class Config:
        from_attributes = True


class PatientProfileUpdate(BaseModel):
    dietary_pattern: str | None = None
    allergies: list[str] | None = None
    food_restrictions: list[str] | None = None
    liked_food_ids: list[str] | None = None
    disliked_food_ids: list[str] | None = None
    activity_level: str | None = None

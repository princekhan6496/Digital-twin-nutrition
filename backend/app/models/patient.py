import uuid
from sqlalchemy import String, Float, Date, ForeignKey, JSON
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
from app.models.base import TimestampMixin, uuid_pk


class Patient(Base, TimestampMixin):
    __tablename__ = "patients"

    id: Mapped[uuid.UUID] = uuid_pk()
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), unique=True, nullable=False)
    doctor_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("doctors.id"), nullable=True)
    date_of_birth: Mapped[Date] = mapped_column(Date, nullable=True)
    sex: Mapped[str] = mapped_column(String(10), default="unspecified")
    height_cm: Mapped[float] = mapped_column(Float, default=170.0)


class PatientProfile(Base, TimestampMixin):
    __tablename__ = "patient_profiles"

    id: Mapped[uuid.UUID] = uuid_pk()
    patient_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("patients.id"), unique=True, nullable=False)
    dietary_pattern: Mapped[str] = mapped_column(String(30), default="omnivore")
    allergies: Mapped[list] = mapped_column(JSON, default=list)
    food_restrictions: Mapped[list] = mapped_column(JSON, default=list)
    liked_food_ids: Mapped[list] = mapped_column(JSON, default=list)
    disliked_food_ids: Mapped[list] = mapped_column(JSON, default=list)
    activity_level: Mapped[str] = mapped_column(String(20), default="moderate")

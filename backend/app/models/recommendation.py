import uuid
from sqlalchemy import String, Float, Boolean, Text, ForeignKey, JSON
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
from app.models.base import TimestampMixin, uuid_pk


class DoctorRecommendation(Base, TimestampMixin):
    __tablename__ = "doctor_recommendations"

    id: Mapped[uuid.UUID] = uuid_pk()
    patient_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False)
    doctor_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("doctors.id"), nullable=False)
    calorie_target: Mapped[float] = mapped_column(Float, nullable=False)
    protein_min_g: Mapped[float] = mapped_column(Float, nullable=False)
    carb_min_g: Mapped[float] = mapped_column(Float, default=0)
    carb_max_g: Mapped[float] = mapped_column(Float, default=1000)
    fat_min_g: Mapped[float] = mapped_column(Float, default=0)
    fat_max_g: Mapped[float] = mapped_column(Float, default=200)
    fiber_min_g: Mapped[float] = mapped_column(Float, default=25)
    sodium_max_mg: Mapped[float] = mapped_column(Float, default=2300)
    sugar_max_g: Mapped[float] = mapped_column(Float, default=50)
    dietary_pattern: Mapped[str] = mapped_column(String(30), default="omnivore")
    allergies: Mapped[list] = mapped_column(JSON, default=list)
    food_restrictions: Mapped[list] = mapped_column(JSON, default=list)
    avoid_sugary_drinks: Mapped[bool] = mapped_column(Boolean, default=False)
    notes: Mapped[str] = mapped_column(Text, default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

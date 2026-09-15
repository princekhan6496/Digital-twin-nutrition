import uuid
from sqlalchemy import String, Float, Boolean, ForeignKey, JSON
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
from app.models.base import TimestampMixin, uuid_pk


class DigitalTwinState(Base, TimestampMixin):
    __tablename__ = "digital_twin_states"

    id: Mapped[uuid.UUID] = uuid_pk()
    patient_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False, index=True)
    weight_kg: Mapped[float] = mapped_column(Float, nullable=False)
    bmi: Mapped[float] = mapped_column(Float, nullable=False)
    bmr_kcal: Mapped[float] = mapped_column(Float, nullable=False)
    tdee_kcal: Mapped[float] = mapped_column(Float, nullable=False)
    avg_daily_calories_7d: Mapped[float] = mapped_column(Float, default=0)
    avg_daily_protein_7d: Mapped[float] = mapped_column(Float, default=0)
    avg_activity_minutes_7d: Mapped[float] = mapped_column(Float, default=0)
    adherence_score_7d: Mapped[float] = mapped_column(Float, default=0)
    nutritional_targets: Mapped[dict] = mapped_column(JSON, default=dict)
    predicted_state: Mapped[dict] = mapped_column(JSON, default=dict)
    actual_observation: Mapped[dict] = mapped_column(JSON, default=dict)
    change_reason: Mapped[str] = mapped_column(String(255), nullable=False)
    is_current: Mapped[bool] = mapped_column(Boolean, default=True)

import uuid
from sqlalchemy import String, JSON, ForeignKey
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
from app.models.base import TimestampMixin, uuid_pk


class SimulationRun(Base, TimestampMixin):
    __tablename__ = "simulation_runs"

    id: Mapped[uuid.UUID] = uuid_pk()
    patient_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False, index=True)
    scenario_name: Mapped[str] = mapped_column(String(100), nullable=False)
    scenario_params: Mapped[dict] = mapped_column(JSON, default=dict)
    baseline_trajectory: Mapped[list] = mapped_column(JSON, default=list)
    scenario_trajectory: Mapped[list] = mapped_column(JSON, default=list)
    summary: Mapped[dict] = mapped_column(JSON, default=dict)

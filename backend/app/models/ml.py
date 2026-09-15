import uuid
from sqlalchemy import Float, Integer, String, Boolean, JSON, ForeignKey
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
from app.models.base import TimestampMixin, uuid_pk


class ModelVersion(Base, TimestampMixin):
    __tablename__ = "model_versions"

    id: Mapped[uuid.UUID] = uuid_pk()
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    version: Mapped[str] = mapped_column(String(50), nullable=False)
    algorithm: Mapped[str] = mapped_column(String(100), nullable=False)
    mae: Mapped[float] = mapped_column(Float, default=0)
    rmse: Mapped[float] = mapped_column(Float, default=0)
    r2: Mapped[float] = mapped_column(Float, default=0)
    trained_on_samples: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    artifact_path: Mapped[str] = mapped_column(String(255), nullable=False)


class Prediction(Base, TimestampMixin):
    __tablename__ = "predictions"

    id: Mapped[uuid.UUID] = uuid_pk()
    patient_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False, index=True)
    model_version_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("model_versions.id"), nullable=False)
    horizon_days: Mapped[int] = mapped_column(Integer, nullable=False)
    predicted_weight_kg: Mapped[float] = mapped_column(Float, nullable=False)
    lower_bound_kg: Mapped[float] = mapped_column(Float, nullable=False)
    upper_bound_kg: Mapped[float] = mapped_column(Float, nullable=False)
    input_features: Mapped[dict] = mapped_column(JSON, default=dict)
    actual_weight_kg: Mapped[float] = mapped_column(Float, nullable=True)

import uuid
from sqlalchemy import String, Float, Integer, ForeignKey, JSON
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
from app.models.base import TimestampMixin, uuid_pk


class DietPlan(Base, TimestampMixin):
    __tablename__ = "diet_plans"

    id: Mapped[uuid.UUID] = uuid_pk()
    patient_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False, index=True)
    recommendation_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("doctor_recommendations.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="PENDING_REVIEW")
    nutrition_score: Mapped[float] = mapped_column(Float, default=0)
    constraint_compliance: Mapped[float] = mapped_column(Float, default=0)
    preference_score: Mapped[float] = mapped_column(Float, default=0)
    diversity_score: Mapped[float] = mapped_column(Float, default=0)
    cost_score: Mapped[float] = mapped_column(Float, default=0)
    overall_score: Mapped[float] = mapped_column(Float, default=0)
    total_calories: Mapped[float] = mapped_column(Float, default=0)
    total_protein_g: Mapped[float] = mapped_column(Float, default=0)
    total_carbs_g: Mapped[float] = mapped_column(Float, default=0)
    total_fat_g: Mapped[float] = mapped_column(Float, default=0)
    total_fiber_g: Mapped[float] = mapped_column(Float, default=0)
    total_sodium_mg: Mapped[float] = mapped_column(Float, default=0)
    explanations: Mapped[list] = mapped_column(JSON, default=list)
    doctor_note: Mapped[str] = mapped_column(String(500), default="")
    reviewed_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("doctors.id"), nullable=True)


class DietPlanItem(Base, TimestampMixin):
    __tablename__ = "diet_plan_items"

    id: Mapped[uuid.UUID] = uuid_pk()
    diet_plan_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("diet_plans.id"), nullable=False, index=True)
    food_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("foods.id"), nullable=False)
    meal_type: Mapped[str] = mapped_column(String(20), nullable=False)
    servings: Mapped[float] = mapped_column(Float, nullable=False)
    day_number: Mapped[int] = mapped_column(Integer, default=1)

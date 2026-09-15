import uuid
from sqlalchemy import String, Float, Boolean, JSON
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
from app.models.base import TimestampMixin, uuid_pk


class Food(Base, TimestampMixin):
    __tablename__ = "foods"

    id: Mapped[uuid.UUID] = uuid_pk()
    food_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    regional_name: Mapped[str] = mapped_column(String(255), default="")
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    serving_size_g: Mapped[float] = mapped_column(Float, nullable=False)
    calories: Mapped[float] = mapped_column(Float, nullable=False)
    protein_g: Mapped[float] = mapped_column(Float, nullable=False)
    carbs_g: Mapped[float] = mapped_column(Float, nullable=False)
    fat_g: Mapped[float] = mapped_column(Float, nullable=False)
    fiber_g: Mapped[float] = mapped_column(Float, default=0)
    sugar_g: Mapped[float] = mapped_column(Float, default=0)
    sodium_mg: Mapped[float] = mapped_column(Float, default=0)
    micronutrients: Mapped[dict] = mapped_column(JSON, default=dict)
    vegetarian: Mapped[bool] = mapped_column(Boolean, default=True)
    vegan: Mapped[bool] = mapped_column(Boolean, default=False)
    allergens: Mapped[list] = mapped_column(JSON, default=list)
    cost_per_serving: Mapped[float] = mapped_column(Float, default=10.0)
    source: Mapped[str] = mapped_column(String(50), default="synthetic_demo")
    meal_type: Mapped[str] = mapped_column(String(20), default="any")

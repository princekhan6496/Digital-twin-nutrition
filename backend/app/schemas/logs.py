import uuid
from datetime import date
from pydantic import BaseModel, Field


class FoodLogCreate(BaseModel):
    patient_id: uuid.UUID
    food_id: uuid.UUID
    log_date: date
    meal_type: str = Field(pattern="^(breakfast|lunch|dinner|snack)$")
    servings: float = Field(gt=0, le=20)


class WeightLogCreate(BaseModel):
    patient_id: uuid.UUID
    log_date: date
    weight_kg: float = Field(gt=20, lt=400)


class ActivityLogCreate(BaseModel):
    patient_id: uuid.UUID
    log_date: date
    activity_minutes: int = Field(ge=0, le=1440)
    activity_type: str = "general"
    calories_burned: float = Field(default=0, ge=0, le=10000)

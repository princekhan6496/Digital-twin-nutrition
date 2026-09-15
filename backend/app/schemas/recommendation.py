import uuid
from datetime import datetime
from pydantic import BaseModel, Field


class RecommendationCreate(BaseModel):
    patient_id: uuid.UUID
    calorie_target: float = Field(gt=800, lt=6000)
    protein_min_g: float = Field(ge=0, le=400)
    carb_min_g: float = Field(default=50, ge=0, le=800)
    carb_max_g: float = Field(default=400, ge=0, le=800)
    fat_min_g: float = Field(default=20, ge=0, le=300)
    fat_max_g: float = Field(default=120, ge=0, le=300)
    fiber_min_g: float = Field(default=25, ge=0, le=100)
    sodium_max_mg: float = Field(default=2300, ge=0, le=10000)
    sugar_max_g: float = Field(default=50, ge=0, le=300)
    dietary_pattern: str = Field(default="omnivore", pattern="^(omnivore|vegetarian|vegan)$")
    allergies: list[str] = []
    food_restrictions: list[str] = []
    avoid_sugary_drinks: bool = False
    notes: str = Field(default="", max_length=2000)


class RecommendationOut(BaseModel):
    id: uuid.UUID
    patient_id: uuid.UUID
    doctor_id: uuid.UUID
    calorie_target: float
    protein_min_g: float
    carb_min_g: float
    carb_max_g: float
    fat_min_g: float
    fat_max_g: float
    fiber_min_g: float
    sodium_max_mg: float
    sugar_max_g: float
    dietary_pattern: str
    allergies: list[str]
    food_restrictions: list[str]
    avoid_sugary_drinks: bool
    notes: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

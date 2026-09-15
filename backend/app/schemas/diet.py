import uuid
from datetime import datetime
from pydantic import BaseModel


class DietPlanItemOut(BaseModel):
    id: uuid.UUID
    food_id: uuid.UUID
    food_name: str
    meal_type: str
    servings: float
    day_number: int
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float

    class Config:
        from_attributes = True


class DietPlanOut(BaseModel):
    id: uuid.UUID
    patient_id: uuid.UUID
    recommendation_id: uuid.UUID
    status: str
    nutrition_score: float
    constraint_compliance: float
    preference_score: float
    diversity_score: float
    cost_score: float
    overall_score: float
    total_calories: float
    total_protein_g: float
    total_carbs_g: float
    total_fat_g: float
    total_fiber_g: float
    total_sodium_mg: float
    explanations: list[str]
    doctor_note: str
    created_at: datetime
    items: list[DietPlanItemOut] = []

    class Config:
        from_attributes = True


class GenerateDietRequest(BaseModel):
    patient_id: uuid.UUID
    days: int = 1


class DietDecisionRequest(BaseModel):
    doctor_note: str = ""


class DietModifyRequest(BaseModel):
    doctor_note: str = ""
    item_ids_to_remove: list[uuid.UUID] = []

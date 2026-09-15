import uuid
from datetime import datetime
from pydantic import BaseModel


class DigitalTwinStateOut(BaseModel):
    id: uuid.UUID
    patient_id: uuid.UUID
    weight_kg: float
    bmi: float
    bmr_kcal: float
    tdee_kcal: float
    avg_daily_calories_7d: float
    avg_daily_protein_7d: float
    avg_activity_minutes_7d: float
    adherence_score_7d: float
    nutritional_targets: dict
    predicted_state: dict
    actual_observation: dict
    change_reason: str
    is_current: bool
    created_at: datetime

    class Config:
        from_attributes = True

import uuid
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class PredictionRequest(BaseModel):
    patient_id: uuid.UUID
    horizon_days: int = 30


class PredictionOut(BaseModel):
    model_config = ConfigDict(protected_namespaces=(), from_attributes=True)

    id: uuid.UUID
    patient_id: uuid.UUID
    horizon_days: int
    predicted_weight_kg: float
    lower_bound_kg: float
    upper_bound_kg: float
    model_version: str
    created_at: datetime


class SimulationRequest(BaseModel):
    patient_id: uuid.UUID
    scenario_name: str
    calorie_delta_pct: float = 0
    activity_delta_pct: float = 0
    adherence_target_pct: float = 100
    horizon_days: int = 30


class SimulationOut(BaseModel):
    id: uuid.UUID
    patient_id: uuid.UUID
    scenario_name: str
    scenario_params: dict
    baseline_trajectory: list
    scenario_trajectory: list
    summary: dict

    class Config:
        from_attributes = True

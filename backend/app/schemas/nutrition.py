import uuid
from pydantic import BaseModel


class FoodOut(BaseModel):
    id: uuid.UUID
    food_name: str
    regional_name: str
    category: str
    serving_size_g: float
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    fiber_g: float
    sugar_g: float
    sodium_mg: float
    micronutrients: dict
    vegetarian: bool
    vegan: bool
    allergens: list[str]
    cost_per_serving: float
    source: str
    meal_type: str

    class Config:
        from_attributes = True

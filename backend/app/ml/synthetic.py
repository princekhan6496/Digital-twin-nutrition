import numpy as np
import pandas as pd
from app.digital_twin.metrics import calculate_bmr, ACTIVITY_MULTIPLIERS

KCAL_PER_KG_FAT = 7700
FEATURE_COLUMNS = [
    "current_weight_kg", "age", "height_cm", "sex_male", "avg_daily_calories_7d",
    "avg_daily_protein_7d", "avg_activity_minutes_7d", "adherence_score_7d", "bmr_kcal", "horizon_days",
]


def generate_training_dataframe(n_samples: int = 6000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(n_samples):
        age = rng.integers(18, 70)
        height_cm = rng.uniform(150, 195)
        sex_male = rng.integers(0, 2)
        weight_kg = rng.uniform(45, 130)
        bmr = calculate_bmr(weight_kg, height_cm, age, "male" if sex_male else "female")
        activity_minutes = rng.uniform(0, 90)
        activity_level = "sedentary" if activity_minutes < 15 else "light" if activity_minutes < 35 else "moderate" if activity_minutes < 60 else "active"
        tdee = bmr * ACTIVITY_MULTIPLIERS[activity_level]
        adherence = rng.uniform(30, 100)
        calorie_target = tdee + rng.uniform(-500, 200)
        avg_calories = calorie_target + (100 - adherence) * rng.uniform(-4, 4)
        avg_protein = rng.uniform(40, 150)
        horizon_days = rng.integers(7, 90)

        daily_deficit = tdee - avg_calories
        adherence_factor = adherence / 100
        daily_weight_change = (daily_deficit / KCAL_PER_KG_FAT) * adherence_factor
        noise = rng.normal(0, 0.03)
        predicted_delta = daily_weight_change * horizon_days + noise * horizon_days ** 0.5
        final_weight = max(35.0, weight_kg + predicted_delta)

        rows.append({
            "current_weight_kg": weight_kg, "age": age, "height_cm": height_cm, "sex_male": sex_male,
            "avg_daily_calories_7d": avg_calories, "avg_daily_protein_7d": avg_protein,
            "avg_activity_minutes_7d": activity_minutes, "adherence_score_7d": adherence,
            "bmr_kcal": bmr, "horizon_days": horizon_days, "target_weight_kg": final_weight,
        })
    return pd.DataFrame(rows)

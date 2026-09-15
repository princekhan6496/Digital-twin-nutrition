from datetime import date


def calculate_age(dob: date | None) -> int:
    if dob is None:
        return 35
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    height_m = height_cm / 100
    return round(weight_kg / (height_m ** 2), 2)


def calculate_bmr(weight_kg: float, height_cm: float, age: int, sex: str) -> float:
    base = 10 * weight_kg + 6.25 * height_cm - 5 * age
    return round(base + 5 if sex == "male" else base - 161, 1)


ACTIVITY_MULTIPLIERS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
    "very_active": 1.9,
}


def calculate_tdee(bmr: float, activity_level: str) -> float:
    return round(bmr * ACTIVITY_MULTIPLIERS.get(activity_level, 1.55), 1)


def calculate_adherence(actual_calories: float, target_calories: float, tolerance: float = 0.15) -> float:
    if target_calories <= 0:
        return 0.0
    deviation = abs(actual_calories - target_calories) / target_calories
    score = max(0.0, 1.0 - deviation / tolerance)
    return round(min(score, 1.0) * 100, 1)

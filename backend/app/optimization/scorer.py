from app.models.nutrition import Food
from app.models.recommendation import DoctorRecommendation


def diversity_score(food_ids: list[str]) -> float:
    if not food_ids:
        return 0.0
    return round(len(set(food_ids)) / len(food_ids) * 100, 1)


def preference_score(foods: list[Food], liked_ids: set[str], disliked_ids: set[str]) -> float:
    if not foods:
        return 0.0
    liked_hits = sum(1 for f in foods if str(f.id) in liked_ids)
    disliked_hits = sum(1 for f in foods if str(f.id) in disliked_ids)
    score = 70 + liked_hits * 10 - disliked_hits * 20
    return round(max(0.0, min(100.0, score)), 1)


def cost_score(foods: list[Food], servings: list[float]) -> float:
    total_cost = sum(f.cost_per_serving * s for f, s in zip(foods, servings))
    return round(max(0.0, 100 - total_cost * 0.5), 1)


def build_explanations(foods: list[Food], recommendation: DoctorRecommendation, liked_ids: set[str]) -> list[str]:
    explanations = []
    for food in foods:
        if food.protein_g >= 15:
            explanations.append(f"{food.food_name} selected to help meet the {recommendation.protein_min_g}g protein target")
        elif str(food.id) in liked_ids:
            explanations.append(f"{food.food_name} selected based on patient food preference")
        elif food.fiber_g >= 5:
            explanations.append(f"{food.food_name} selected to help meet fiber requirement")
        else:
            explanations.append(f"{food.food_name} included to balance calorie and macronutrient targets")
    if recommendation.allergies:
        explanations.append(f"Foods containing {', '.join(recommendation.allergies)} were excluded due to allergy constraints")
    if recommendation.sodium_max_mg:
        explanations.append(f"Sodium kept under {recommendation.sodium_max_mg}mg per doctor constraint")
    return explanations


def overall_score(nutrition: float, compliance: float, preference: float, diversity: float, cost: float) -> float:
    return round(0.35 * compliance + 0.25 * nutrition + 0.2 * preference + 0.1 * diversity + 0.1 * cost, 1)

from dataclasses import dataclass
from ortools.sat.python import cp_model
from app.models.nutrition import Food
from app.models.recommendation import DoctorRecommendation

SCALE = 10
MAX_SERVINGS_PER_MEAL = 3
MAX_SERVINGS_PER_FOOD_PER_DAY = 4
MEAL_TYPES = ["breakfast", "lunch", "dinner", "snack"]


@dataclass
class OptimizationResult:
    feasible: bool
    selections: list[tuple[str, str, float]]
    reason: str = ""


def filter_candidates(foods: list[Food], recommendation: DoctorRecommendation, allergies: list[str],
                       food_restrictions: list[str], disliked_ids: set[str]) -> list[Food]:
    blocked_allergens = set(a.lower() for a in (recommendation.allergies + allergies))
    blocked_categories = set(c.lower() for c in (recommendation.food_restrictions + food_restrictions))
    pattern = recommendation.dietary_pattern
    result = []
    for food in foods:
        if str(food.id) in disliked_ids:
            continue
        if blocked_allergens & set(a.lower() for a in food.allergens):
            continue
        if food.category.lower() in blocked_categories:
            continue
        if pattern == "vegan" and not food.vegan:
            continue
        if pattern == "vegetarian" and not food.vegetarian:
            continue
        if recommendation.avoid_sugary_drinks and food.category.lower() == "beverage" and food.sugar_g > 5:
            continue
        result.append(food)
    return result


def _slots_for_food(food: Food) -> list[str]:
    return MEAL_TYPES if food.meal_type == "any" else [food.meal_type]


def optimize_day(foods: list[Food], recommendation: DoctorRecommendation, liked_ids: set[str],
                  recently_used_ids: set[str]) -> OptimizationResult:
    if len(foods) < 4:
        return OptimizationResult(False, [], "Fewer than 4 compliant foods available after applying allergy and dietary restrictions")

    model = cp_model.CpModel()

    x: dict[tuple[str, str], cp_model.IntVar] = {}
    for food in foods:
        for meal in _slots_for_food(food):
            x[(str(food.id), meal)] = model.NewIntVar(0, MAX_SERVINGS_PER_MEAL, f"{food.id}_{meal}")

    for food in foods:
        keys = [x[(str(food.id), meal)] for meal in _slots_for_food(food)]
        if len(keys) > 1:
            model.Add(sum(keys) <= MAX_SERVINGS_PER_FOOD_PER_DAY)

    for meal in MEAL_TYPES:
        keys = [v for (fid, m), v in x.items() if m == meal]
        if not keys:
            return OptimizationResult(False, [], f"No compliant foods available for {meal}")
        model.Add(sum(keys) >= 1)

    def total_of(attr: str):
        return sum(int(getattr(food, attr) * SCALE) * x[(str(food.id), meal)] for food in foods for meal in _slots_for_food(food))

    total_cal = total_of("calories")
    total_protein = total_of("protein_g")
    total_carbs = total_of("carbs_g")
    total_fat = total_of("fat_g")
    total_fiber = total_of("fiber_g")
    total_sodium = total_of("sodium_mg")
    total_sugar = total_of("sugar_g")

    model.Add(total_sodium <= int(recommendation.sodium_max_mg * SCALE))
    model.Add(total_sugar <= int(recommendation.sugar_max_g * SCALE))
    model.Add(total_protein >= int(recommendation.protein_min_g * SCALE))
    model.Add(total_carbs >= int(recommendation.carb_min_g * SCALE))
    model.Add(total_carbs <= int(recommendation.carb_max_g * SCALE))
    model.Add(total_fat >= int(recommendation.fat_min_g * SCALE))
    model.Add(total_fat <= int(recommendation.fat_max_g * SCALE))
    model.Add(total_fiber >= int(recommendation.fiber_min_g * SCALE))

    target_cal = int(recommendation.calorie_target * SCALE)
    cal_dev = model.NewIntVar(0, 10_000_000, "cal_dev")
    model.AddAbsEquality(cal_dev, total_cal - target_cal)

    preference_terms = []
    for (fid, meal), var in x.items():
        weight = 0
        if fid in liked_ids:
            weight -= 15
        if fid in recently_used_ids:
            weight += 8
        if weight != 0:
            preference_terms.append(weight * var)

    model.Minimize(4 * cal_dev + sum(preference_terms))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 8
    solver.parameters.num_search_workers = 4
    status = solver.Solve(model)

    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return OptimizationResult(
            False, [],
            "No feasible diet plan satisfies the doctor's protein/carb/fat/fiber/sodium/sugar constraints "
            "with the compliant food set",
        )

    selections = []
    for (fid, meal), var in x.items():
        servings = solver.Value(var)
        if servings > 0:
            selections.append((fid, meal, float(servings)))
    return OptimizationResult(True, selections)

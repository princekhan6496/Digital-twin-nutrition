import random
from sqlalchemy.orm import Session
from app.models.nutrition import Food
from app.models.recommendation import DoctorRecommendation
from app.optimization.optimizer import filter_candidates, optimize_day, MEAL_TYPES
from app.optimization import validator, scorer


def _totals(foods_with_servings: list[tuple[Food, float]]) -> dict:
    keys = ["calories", "protein_g", "carbs_g", "fat_g", "fiber_g", "sodium_mg", "sugar_g"]
    totals = {k: 0.0 for k in keys}
    for food, servings in foods_with_servings:
        totals["calories"] += food.calories * servings
        totals["protein_g"] += food.protein_g * servings
        totals["carbs_g"] += food.carbs_g * servings
        totals["fat_g"] += food.fat_g * servings
        totals["fiber_g"] += food.fiber_g * servings
        totals["sodium_mg"] += food.sodium_mg * servings
        totals["sugar_g"] += food.sugar_g * servings
    return totals


def _random_baseline(candidates: list[Food], recommendation: DoctorRecommendation) -> list[tuple[Food, float]]:
    selection = []
    for meal in MEAL_TYPES:
        pool = [f for f in candidates if f.meal_type in (meal, "any")] or candidates
        food = random.choice(pool)
        selection.append((food, float(random.randint(1, 2))))
    return selection


def _rule_based(candidates: list[Food], recommendation: DoctorRecommendation) -> list[tuple[Food, float]]:
    selection = []
    ranked = sorted(candidates, key=lambda f: f.protein_g / max(f.calories, 1), reverse=True)
    for meal in MEAL_TYPES:
        pool = [f for f in ranked if f.meal_type in (meal, "any")] or ranked
        selection.append((pool[0], 1.0))
    return selection


def _optimized_no_feedback(candidates: list[Food], recommendation: DoctorRecommendation) -> list[tuple[Food, float]]:
    result = optimize_day(candidates, recommendation, set(), set())
    if not result.feasible:
        return []
    food_map = {str(f.id): f for f in candidates}
    return [(food_map[fid], servings) for fid, _, servings in result.selections]


def _optimized_with_twin_feedback(candidates: list[Food], recommendation: DoctorRecommendation,
                                   liked_ids: set[str], recently_used: set[str]) -> list[tuple[Food, float]]:
    result = optimize_day(candidates, recommendation, liked_ids, recently_used)
    if not result.feasible:
        return []
    food_map = {str(f.id): f for f in candidates}
    return [(food_map[fid], servings) for fid, _, servings in result.selections]


def _metrics(foods_with_servings: list[tuple[Food, float]], recommendation: DoctorRecommendation, liked_ids: set[str]) -> dict:
    if not foods_with_servings:
        return {"feasible": False}
    totals = _totals(foods_with_servings)
    compliance = validator.compliance_score(totals, recommendation)
    food_ids = [str(f.id) for f, _ in foods_with_servings]
    diversity = scorer.diversity_score(food_ids)
    preference = scorer.preference_score([f for f, _ in foods_with_servings], liked_ids, set())
    violation = 0
    if totals["sodium_mg"] > recommendation.sodium_max_mg:
        violation += 1
    if totals["sugar_g"] > recommendation.sugar_max_g:
        violation += 1
    return {
        "feasible": True,
        "calorie_deviation_pct": round(abs(totals["calories"] - recommendation.calorie_target) / recommendation.calorie_target * 100, 1),
        "protein_adequacy_pct": round(min(totals["protein_g"] / max(recommendation.protein_min_g, 1), 1.5) * 100, 1),
        "fiber_adequacy_pct": round(min(totals["fiber_g"] / max(recommendation.fiber_min_g, 1), 1.5) * 100, 1),
        "sodium_compliant": totals["sodium_mg"] <= recommendation.sodium_max_mg,
        "constraint_violation_rate_pct": round(violation / 2 * 100, 1),
        "preference_satisfaction": preference,
        "meal_diversity_pct": diversity,
        "estimated_daily_cost": round(sum(f.cost_per_serving * s for f, s in foods_with_servings), 1),
        "constraint_compliance_score": compliance,
    }


def run_evaluation(db: Session, recommendation: DoctorRecommendation, liked_ids: list[str],
                    disliked_ids: list[str], recently_used: list[str]) -> dict:
    all_foods = db.query(Food).all()
    candidates = filter_candidates(all_foods, recommendation, [], [], set(disliked_ids))
    liked_set = set(liked_ids)

    strategies = {
        "random_baseline": _random_baseline(candidates, recommendation),
        "rule_based": _rule_based(candidates, recommendation),
        "optimization_only": _optimized_no_feedback(candidates, recommendation),
        "optimization_with_twin_feedback": _optimized_with_twin_feedback(candidates, recommendation, liked_set, set(recently_used)),
    }
    return {name: _metrics(selection, recommendation, liked_set) for name, selection in strategies.items()}

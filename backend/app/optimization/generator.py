import uuid
from sqlalchemy.orm import Session
from app.models.nutrition import Food
from app.models.recommendation import DoctorRecommendation
from app.models.diet import DietPlan, DietPlanItem
from app.optimization.optimizer import optimize_day, filter_candidates
from app.optimization import validator, scorer


class InfeasibleDietError(Exception):
    pass


def recompute_plan_metrics(db: Session, plan: DietPlan, recommendation: DoctorRecommendation,
                            liked_ids: list[str], disliked_ids: list[str]) -> DietPlan:
    from app.repositories import diet_repo
    rows = diet_repo.plan_items_with_food(db, plan.id)

    if not rows:
        for field in ("total_calories", "total_protein_g", "total_carbs_g", "total_fat_g",
                      "total_fiber_g", "total_sodium_mg", "nutrition_score", "constraint_compliance",
                      "preference_score", "diversity_score", "cost_score", "overall_score"):
            setattr(plan, field, 0.0)
        plan.explanations = []
        db.add(plan)
        db.commit()
        db.refresh(plan)
        return plan

    days = max(item.day_number for item, _ in rows)
    totals = {"calories": 0.0, "protein_g": 0.0, "carbs_g": 0.0, "fat_g": 0.0, "fiber_g": 0.0, "sodium_mg": 0.0, "sugar_g": 0.0}
    food_ids_by_day: list[str] = []
    for item, food in rows:
        totals["calories"] += food.calories * item.servings
        totals["protein_g"] += food.protein_g * item.servings
        totals["carbs_g"] += food.carbs_g * item.servings
        totals["fat_g"] += food.fat_g * item.servings
        totals["fiber_g"] += food.fiber_g * item.servings
        totals["sodium_mg"] += food.sodium_mg * item.servings
        totals["sugar_g"] += food.sugar_g * item.servings
        food_ids_by_day.append(str(food.id))

    avg_totals = {k: round(v / days, 1) for k, v in totals.items()}
    compliance = validator.compliance_score(avg_totals, recommendation)
    diversity = scorer.diversity_score(food_ids_by_day)

    distinct_foods = list({str(food.id): food for _, food in rows}.values())
    liked_set, disliked_set = set(liked_ids), set(disliked_ids)
    preference = scorer.preference_score(distinct_foods, liked_set, disliked_set)

    item_foods = [food for _, food in rows]
    item_servings_per_day = [item.servings / days for item, _ in rows]
    cost = scorer.cost_score(item_foods, item_servings_per_day)

    cal_dev_ratio = abs(avg_totals["calories"] - recommendation.calorie_target) / max(recommendation.calorie_target, 1)
    nutrition = round(max(0.0, 100 - cal_dev_ratio * 100), 1)
    overall = scorer.overall_score(nutrition, compliance, preference, diversity, cost)
    explanations = scorer.build_explanations(distinct_foods, recommendation, liked_set)

    plan.total_calories = avg_totals["calories"]
    plan.total_protein_g = avg_totals["protein_g"]
    plan.total_carbs_g = avg_totals["carbs_g"]
    plan.total_fat_g = avg_totals["fat_g"]
    plan.total_fiber_g = avg_totals["fiber_g"]
    plan.total_sodium_mg = avg_totals["sodium_mg"]
    plan.nutrition_score = nutrition
    plan.constraint_compliance = compliance
    plan.preference_score = preference
    plan.diversity_score = diversity
    plan.cost_score = cost
    plan.overall_score = overall
    plan.explanations = explanations

    db.add(plan)
    db.commit()
    db.refresh(plan)
    return plan


class DietPlanGenerator:
    def __init__(self, db: Session):
        self.db = db

    def generate(self, patient_id: uuid.UUID, recommendation: DoctorRecommendation,
                 allergies: list[str], food_restrictions: list[str],
                 liked_ids: list[str], disliked_ids: list[str], days: int = 1) -> DietPlan:
        all_foods = self.db.query(Food).all()
        candidates = filter_candidates(all_foods, recommendation, allergies, food_restrictions, set(disliked_ids))

        plan = DietPlan(patient_id=patient_id, recommendation_id=recommendation.id, status="PENDING_REVIEW")
        self.db.add(plan)
        self.db.flush()

        used_ids: set[str] = set()
        food_map = {str(f.id): f for f in candidates}

        for day in range(1, days + 1):
            result = optimize_day(candidates, recommendation, set(liked_ids), used_ids)
            if not result.feasible:
                self.db.rollback()
                raise InfeasibleDietError(result.reason)
            day_food_ids = []
            for food_id, meal_type, servings in result.selections:
                food = food_map[food_id]
                item = DietPlanItem(diet_plan_id=plan.id, food_id=food.id, meal_type=meal_type, servings=servings, day_number=day)
                self.db.add(item)
                day_food_ids.append(food_id)
            used_ids.update(day_food_ids)

        self.db.flush()
        return recompute_plan_metrics(self.db, plan, recommendation, liked_ids, disliked_ids)

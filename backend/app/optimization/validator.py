from app.models.recommendation import DoctorRecommendation


def compliance_score(totals: dict, recommendation: DoctorRecommendation) -> float:
    checks = []
    checks.append(1.0 if totals["sodium_mg"] <= recommendation.sodium_max_mg else 0.0)
    checks.append(1.0 if totals["sugar_g"] <= recommendation.sugar_max_g else 0.0)
    checks.append(1.0 if totals["protein_g"] >= recommendation.protein_min_g * 0.95 else totals["protein_g"] / max(recommendation.protein_min_g, 1))
    checks.append(1.0 if totals["fiber_g"] >= recommendation.fiber_min_g * 0.9 else totals["fiber_g"] / max(recommendation.fiber_min_g, 1))
    cal_dev = abs(totals["calories"] - recommendation.calorie_target) / max(recommendation.calorie_target, 1)
    checks.append(max(0.0, 1.0 - cal_dev / 0.15))
    return round(sum(checks) / len(checks) * 100, 1)

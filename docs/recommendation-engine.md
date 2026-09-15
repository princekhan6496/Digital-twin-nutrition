# Doctor Recommendations and the Diet Optimization Engine

## Doctor recommendations

`DoctorRecommendation` (`backend/app/models/recommendation.py`) captures calorie target, protein/carb/fat
ranges, fiber minimum, sodium/sugar ceilings, dietary pattern, allergy list, food restrictions, an
avoid-sugary-drinks flag, and free-text notes. Only one recommendation is active per patient at a time
(`is_active`); issuing a new one deactivates the previous one and immediately refreshes the digital twin.

Doctor-defined constraints always take precedence over patient preferences: preferences (`liked_food_ids`,
`disliked_food_ids`, `food_restrictions` on `PatientProfile`) only influence the *objective* (soft scoring), while
allergies, dietary pattern, and every doctor-specified nutrient bound (protein minimum, carb range, fat range,
fiber minimum, sodium maximum, sugar maximum) are enforced as **hard constraints** the solver cannot violate.
Only the calorie *target* is treated as soft (minimized deviation), since it is a target rather than a doctor
specified range and food combinations rarely land on it exactly.

## Optimization pipeline (`backend/app/optimization/`)

1. `optimizer.filter_candidates` removes foods containing any recommendation- or profile-declared allergen,
   foods in a restricted category, foods violating the dietary pattern (vegan/vegetarian), and disliked foods.
2. `optimizer.optimize_day` builds a Google OR-Tools CP-SAT model with one decision variable per
   **(food, meal slot)** pair rather than per food - a food marked `meal_type="any"` gets a separate variable
   for breakfast/lunch/dinner/snack, so the meal a food is mathematically assigned to in the solution is exactly
   the meal it is displayed under (this replaced an earlier version that solved per-food and then relabeled
   flexible foods to "snack" after the fact, which could disagree with what the solver actually used to satisfy
   meal coverage).
   - **Hard constraints**: at least one food per meal slot (breakfast/lunch/dinner/snack), protein >= minimum,
     carbs and fat within their doctor-specified ranges, fiber >= minimum, sodium <= maximum, sugar <= maximum
   - **Soft objective** (minimized): calorie deviation from target, a bonus for liked foods, a penalty for foods
     used on a previous day (encourages diversity across a multi-day plan)
   - If the solver returns `INFEASIBLE`, the caller receives a specific reason (e.g. "fewer than 4 compliant
     foods available") instead of a silently invalid plan
3. `DietPlanGenerator.generate` calls the solver once per requested day, persists `DietPlanItem` rows, then calls
   `recompute_plan_metrics` to aggregate daily totals and scores from the persisted items
4. `validator.compliance_score` checks the aggregated plan against the recommendation's hard/soft targets
5. `scorer.py` computes diversity (unique/total foods), preference fit (liked/disliked hits), cost, and an
   overall weighted score; `scorer.build_explanations` produces one human-readable reason per selected food
   ("selected to help meet the 80g protein target", "excluded due to allergy constraints", etc.)

`recompute_plan_metrics` (`backend/app/optimization/generator.py`) is a standalone function reused both right
after generation and whenever a doctor removes items via the modify workflow below, so totals/scores on a plan
always reflect its current items rather than the numbers computed at generation time.

## Doctor approval workflow

Every generated plan starts as `PENDING_REVIEW`. A doctor can:

- **Approve** - the plan becomes visible to the patient at `/api/diet/{patient_id}/current`; any previously
  approved plan for the same patient is demoted to `MODIFIED`
- **Reject** - the plan is marked `REJECTED` and never shown to the patient
- **Modify** - specific `DietPlanItem` rows can be removed; the plan is marked `MODIFIED` and its totals/scores
  are recalculated from the remaining items via `recompute_plan_metrics`

Doctor notes and the reviewing doctor's ID are stored on the plan for audit purposes, and every transition is
also written to `audit_logs` via `app/services/audit_service.py`.

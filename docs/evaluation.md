# Evaluation

`backend/app/services/evaluation_service.py` runs four diet-generation strategies against the same active
recommendation and food catalog so the value of optimization (and of digital-twin-driven personalization) is
measurable rather than asserted:

1. **random_baseline** - picks one random compliant food per meal slot with a random serving count
2. **rule_based** - greedily picks the highest protein-per-calorie food per meal slot (a simple heuristic a
   human might use, but with no global constraint awareness)
3. **optimization_only** - the OR-Tools solver with no preference or diversity weighting (equivalent to a
   first-time patient with no history)
4. **optimization_with_twin_feedback** - the OR-Tools solver using the patient's actual liked/disliked foods and
   recently-used foods, i.e. the real system behavior after the feedback loop has run

For each strategy, `run_evaluation` reports:

- `calorie_deviation_pct` - |actual - target| / target
- `protein_adequacy_pct` - actual protein vs. minimum target (capped at 150%)
- `fiber_adequacy_pct` - actual fiber vs. minimum target (capped at 150%)
- `sodium_compliant` - whether the hard sodium ceiling was respected
- `constraint_violation_rate_pct` - fraction of hard constraints (sodium, sugar) violated
- `preference_satisfaction` - `scorer.preference_score` applied to the selection
- `meal_diversity_pct` - unique foods / total foods selected
- `estimated_daily_cost` - sum of `cost_per_serving * servings`
- `constraint_compliance_score` - the same composite score used on real diet plans

This is exposed to doctors/admins at `GET /api/analytics/{patient_id}/evaluation` and in the doctor's patient
detail page ("Evaluation: Optimization vs Baselines" panel). In practice the random and rule-based baselines
routinely violate the sodium/sugar ceilings or miss protein targets, while both optimization strategies respect
every hard constraint by construction; `optimization_with_twin_feedback` additionally improves
`preference_satisfaction` over `optimization_only` because it has real patient like/dislike data to work with.

## ML evaluation

`backend/app/ml/train.py` reports MAE, RMSE, and R² on a held-out 20% test split every time the model is
trained; these are stored on the `model_versions` row and visible to admins, rather than being hardcoded or
asserted without measurement.

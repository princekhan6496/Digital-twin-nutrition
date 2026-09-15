# Architecture

## Data flow

```
Doctor Recommendation --> Digital Twin --> Diet Optimization (OR-Tools) --> Doctor Approval
      ^                                                                          |
      |                                                                          v
Prediction <-- Digital Twin Update <-- Patient Logs (food/weight/activity) <-- Approved Diet
      |
      v
What-If Simulation --> informs next Doctor Recommendation
```

Every step is a real, callable code path (not mocked):

1. A doctor issues a `DoctorRecommendation` (`app/api/recommendations.py`), which immediately triggers
   `DigitalTwinService.create_or_update_state` to refresh the patient's twin against the new targets.
2. `DietPlanGenerator` (`app/optimization/generator.py`) filters the food catalog against allergies/pattern,
   then calls `optimize_day` (Google OR-Tools CP-SAT) once per day, persisting a `DietPlan` + `DietPlanItem`
   rows with `status=PENDING_REVIEW`.
3. A doctor approves, modifies, or rejects the plan (`app/services/diet_service.py`); only `APPROVED` plans are
   served to the patient via `/api/diet/{patient_id}/current`.
4. The patient logs meals/weight/activity (`app/api/logs.py`); each weight/activity log immediately triggers a
   new digital twin state (a new `DigitalTwinState` row, never an in-place mutation of history).
5. `WeightPredictor` (`app/ml/predict.py`) runs the trained RandomForest model against the current twin state to
   predict future weight, storing the result and attaching it back onto the twin's `predicted_state`.
6. `SimulationService` (`app/services/simulation_service.py`) reuses the same trained model to compare a
   baseline trajectory against a hypothetical scenario (different calories/activity/adherence).
7. `evaluation_service.py` runs four diet-generation strategies side by side (random, rule-based,
   optimization-only, optimization+twin-feedback) so the improvement from optimization and personalization is
   measurable, not asserted.

## Backend layering

- `models/` - SQLAlchemy ORM tables (one file per domain area)
- `schemas/` - Pydantic request/response contracts
- `repositories/` - plain data-access functions, no business logic
- `services/` - business logic and orchestration (auth, access control, diet workflow, analytics, evaluation)
- `digital_twin/`, `optimization/`, `ml/` - the three core AI/ML subsystems, each self-contained
- `api/` - FastAPI routers; every mutating/patient-scoped route depends on `access_service` for authorization

## Authorization model

`app/core/deps.py` decodes the JWT and loads the `User`. `app/services/access_service.py` is the single place
that decides whether a given user may act on a given `patient_id`:

- `admin` - unrestricted
- `patient` - only their own patient record (`patient.user_id == user.id`)
- `doctor` - only patients where `patient.doctor_id` matches the doctor's own row

This function is called from every endpoint that takes a `patient_id`, so authorization cannot be bypassed by
changing an ID in the request.

## Why OR-Tools instead of an LLM

Diet generation is a constrained combinatorial optimization problem (macro/micro targets, hard allergy and
sodium/sugar ceilings, meal-slot coverage) with a well-defined objective. CP-SAT gives deterministic,
reproducible, auditable plans and can prove infeasibility, which an LLM cannot guarantee. See
`docs/recommendation-engine.md`.

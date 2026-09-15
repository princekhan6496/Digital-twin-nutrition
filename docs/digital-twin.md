# Digital Twin

The digital twin is implemented as an append-only history of `DigitalTwinState` rows
(`backend/app/models/digital_twin.py`), not a single mutable profile row. Each state has:

- `weight_kg`, `bmi`, `bmr_kcal`, `tdee_kcal` - computed via `app/digital_twin/metrics.py` (Mifflin-St Jeor BMR,
  activity-multiplier TDEE)
- `avg_daily_calories_7d`, `avg_daily_protein_7d`, `avg_activity_minutes_7d` - rolling 7-day averages computed
  from `daily_food_logs` / `activity_history`
- `adherence_score_7d` - deviation of actual vs. target calories, tolerance-scaled to 0-100
- `nutritional_targets` - a snapshot of the active doctor recommendation's key targets at that point in time
- `predicted_state` / `actual_observation` - the model's most recent prediction and the latest observed values.
  `actual_observation` also carries a `prediction_reconciliation` entry whenever a new weight log resolves an
  earlier prediction (see "Closing the feedback loop" in `docs/ml-pipeline.md`), enabling predicted-vs-actual
  comparison in the Progress page
- `change_reason` - a human-readable audit trail entry ("New doctor recommendation issued", "New weight logged", etc.)
- `is_current` - exactly one state per patient is flagged current; creating a new state flips the previous one

## `DigitalTwinService` (`backend/app/digital_twin/service.py`)

- `create_or_update_state(patient, reason)` - recomputes every derived metric from the latest logs and the
  active recommendation, then writes a brand new state row (never edits history in place)
- `get_current(patient_id)` / `get_history(patient_id)` - read paths used by the API and analytics
- `attach_prediction(patient_id, predicted_state)` - lets the ML prediction pipeline write its output back onto
  the twin without creating a redundant state

## When a new state is created

- A doctor issues or changes a recommendation
- A patient logs a new weight entry
- A patient logs a new activity entry
- A doctor/patient explicitly calls `POST /api/patients/{id}/digital-twin/refresh`

This means the twin is always a live reflection of the patient's most recent behavior and the currently active
clinical constraints, and its full history is queryable for the timeline shown in the Digital Twin page.

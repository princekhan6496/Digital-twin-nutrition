# Machine Learning Pipeline

## Task

Weight trajectory prediction: given a patient's current digital twin state (weight, BMR, 7-day average calories/
protein/activity, adherence) and a prediction horizon in days, predict the expected weight at that horizon with
an approximate 95% interval.

## Training data (`backend/app/ml/synthetic.py`)

No real longitudinal clinical dataset is available for this project, so training data is generated from an
energy-balance model (~7700 kcal per kg of body fat) with randomized patient demographics, activity levels,
calorie targets, and adherence, plus Gaussian noise scaled by the square root of the horizon. Every row is
physiologically grounded (BMR/TDEE computed with the same Mifflin-St Jeor formula used elsewhere in the app)
rather than arbitrary random numbers, but it is still **synthetic** and explicitly not clinical evidence.

## Model (`backend/app/ml/train.py`)

- Algorithm: `RandomForestRegressor` (200 trees, max depth 12) - chosen over deep learning because the feature
  set is small, tabular, and the relationship (calorie balance x adherence x time) is well captured by tree
  ensembles without requiring large data volumes
- Train/test split: 80/20, evaluated with **MAE**, **RMSE**, **R²** on the held-out set (real metrics computed
  every training run, not fabricated numbers)
- Residual standard deviation on the test set is stored alongside the model and used to build a 95% interval
  (±1.96 sigma) at inference time
- The trained model, its residual std, and its feature order are serialized with `joblib` to
  `MODEL_PATH/weight_predictor_<version>.joblib`; a corresponding `ModelVersion` row records the algorithm,
  metrics, sample count, and artifact path for versioning

## Inference (`backend/app/ml/predict.py`)

`WeightPredictor.predict` loads the currently active `ModelVersion`, builds the feature vector from the
patient's live digital twin state, and returns a `Prediction` row with `predicted_weight_kg`, `lower_bound_kg`,
`upper_bound_kg`, `model_version`, and the exact `input_features` used - enabling later predicted-vs-actual
comparison in the analytics endpoint.

## Closing the feedback loop: predicted vs. actual

`DigitalTwinService._reconcile_predictions` (`backend/app/digital_twin/service.py`) runs every time a new weight
is logged: it looks for any earlier `Prediction` whose target date (`created_at + horizon_days`) falls within a
few days of the new observation and, if found, fills in that prediction's `actual_weight_kg`. The resulting
error is written onto the new digital twin state's `actual_observation` field and surfaced in
`/api/analytics/{patient_id}` as `predicted_vs_actual`, and in the Progress page. This is what makes the loop
genuinely closed rather than one-directional: predictions get checked against what actually happened, not just
generated and forgotten.

## Honesty about the "vs. actual" comparison

Both the training data *and* the reconciliation check above are internally consistent with the same
energy-balance assumptions - the model is not being validated against independently-collected real clinical
outcomes. The reported MAE/RMSE/R² and the predicted-vs-actual comparison demonstrate that the pipeline is
wired correctly end-to-end (real training, real inference, real reconciliation), not that the model has
clinical predictive accuracy. This is stated explicitly in the README and should be repeated in any
presentation of this project: **treat all prediction/simulation output as a software demonstration, not
validated medical forecasting**, until the model is retrained on real longitudinal patient data.

## Model versioning

`model_versions` stores every trained model with its metrics; only one is flagged `is_active` at a time. Admins
can view all trained versions and their metrics at `/api/admin/model-versions`.

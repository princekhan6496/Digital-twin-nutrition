import os
import joblib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from app.ml.synthetic import generate_training_dataframe, FEATURE_COLUMNS
from app.core.config import settings


def train_weight_model() -> dict:
    df = generate_training_dataframe()
    X = df[FEATURE_COLUMNS].values
    y = df["target_weight_kg"].values
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestRegressor(n_estimators=200, max_depth=12, min_samples_leaf=3, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    residuals = y_test - predictions
    mae = mean_absolute_error(y_test, predictions)
    rmse = float(np.sqrt(mean_squared_error(y_test, predictions)))
    r2 = r2_score(y_test, predictions)
    residual_std = float(np.std(residuals))

    os.makedirs(settings.model_path, exist_ok=True)
    version = "1.0.0"
    artifact_path = os.path.join(settings.model_path, f"weight_predictor_{version}.joblib")
    joblib.dump({"model": model, "residual_std": residual_std, "features": FEATURE_COLUMNS}, artifact_path)

    return {
        "name": "weight_trajectory_predictor",
        "version": version,
        "algorithm": "RandomForestRegressor",
        "mae": round(float(mae), 3),
        "rmse": round(rmse, 3),
        "r2": round(float(r2), 4),
        "trained_on_samples": len(df),
        "artifact_path": artifact_path,
    }


if __name__ == "__main__":
    print(train_weight_model())

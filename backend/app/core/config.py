from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    environment: str = "development"
    database_url: str = "postgresql://postgres:root@localhost:5432/digital_twin_nutrition"
    jwt_secret: str = "MyDigitalTwinNutritionProjectSecret2026SecureKey"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 12
    cors_origins: str = "http://localhost:5173"
    model_path: str = "./data/models"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        protected_namespaces=("settings_",)
    )


INSECURE_JWT_SECRETS = {
    "dev-secret-change-me",
    "change-this-to-a-long-random-secret-in-production",
    ""
}


settings = Settings()


if (
    settings.environment == "production"
    and (
        settings.jwt_secret in INSECURE_JWT_SECRETS
        or len(settings.jwt_secret) < 32
    )
):
    raise RuntimeError(
        "Refusing to start with ENVIRONMENT=production and a missing/default/short JWT_SECRET. "
        "Set a long random JWT_SECRET (32+ characters) in the environment before deploying to production."
    )
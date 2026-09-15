import os
os.environ["DATABASE_URL"] = "sqlite:///./test.db"

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.core.database import Base, get_db
import app.models
from app.main import app
from app.nutrition.importer import import_csv
from app.models.ml import ModelVersion
from app.models.user import User
from app.core.security import hash_password

engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

CSV_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "nutrition", "foods_synthetic_demo.csv")


@pytest.fixture(scope="session")
def trained_model():
    from app.core.config import settings
    settings.model_path = "/tmp/test_models"
    from app.ml.train import train_weight_model
    return train_weight_model()


@pytest.fixture(scope="function")
def db_session(trained_model):
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    import_csv(session, os.path.abspath(CSV_PATH))
    session.add(ModelVersion(**trained_model))
    session.commit()
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


def _test_db_session(client) -> Session:
    override = app.dependency_overrides[get_db]
    return next(override())


def _bootstrap_admin_token(client, password: str = "BootstrapAdmin123") -> str:
    db = _test_db_session(client)
    email = "bootstrap-admin@test.internal"
    existing = db.query(User).filter(User.email == email).first()
    if not existing:
        db.add(User(email=email, hashed_password=hash_password(password), full_name="Bootstrap Admin", role="admin"))
        db.commit()
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def register_user(client, email, role, password="TestPass123", **kwargs):
    """Mirrors production access control: patients self-register publicly, doctors are created by
    an admin, and admins are only ever created directly (as seed.py does), never through the API."""
    if role == "patient":
        payload = {"email": email, "password": password, "full_name": "Test User", **kwargs}
        response = client.post("/api/auth/register", json=payload)
        assert response.status_code == 200, response.text
        return response.json()

    if role == "doctor":
        admin_token = _bootstrap_admin_token(client)
        payload = {"email": email, "password": password, "full_name": "Test User", **kwargs}
        response = client.post("/api/auth/doctors", json=payload, headers=auth_header(admin_token))
        assert response.status_code == 201, response.text
        return response.json()

    if role == "admin":
        db = _test_db_session(client)
        db.add(User(email=email, hashed_password=hash_password(password), full_name="Test User", role="admin"))
        db.commit()
        response = client.post("/api/auth/login", json={"email": email, "password": password})
        assert response.status_code == 200, response.text
        return response.json()

    raise ValueError(f"Unsupported role in tests: {role}")


def auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}

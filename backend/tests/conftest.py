"""Shared pytest fixtures using an isolated SQLite database per test session."""

import os
from pathlib import Path
import sys
import tempfile

# Ensure backend root is importable
BACKEND_ROOT = Path(__file__).resolve().parent.parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

# Configure isolated test environment BEFORE importing app
_tmp_db_dir = tempfile.mkdtemp(prefix="resume_matcher_tests_")
os.environ["DATABASE_URL"] = f"sqlite:///{Path(_tmp_db_dir, 'test.db').as_posix()}"
os.environ["UPLOAD_DIR"] = str(Path(_tmp_db_dir, "uploads"))
os.environ["SECRET_KEY"] = "test-secret-key-for-automated-pytest-suite-123456"
os.environ["ENABLE_DNS_EMAIL_CHECK"] = "false"
os.environ["EXPOSE_DEV_VERIFICATION_TOKEN"] = "true"
os.environ["GOOGLE_CLIENT_ID"] = "test-google-client-id.apps.googleusercontent.com"

from fastapi.testclient import TestClient
import pytest

from app.config.database import Base, engine
from app.main import app


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def verified_user_headers(client):
    """Register, verify, and log in a genuine test user, returning auth headers."""
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Priya Sharma",
            "email": "priya.sharma@gmail.com",
            "password": "StrongPassword123",
        },
    )
    assert reg.status_code == 201, reg.text
    token = reg.json()["dev_verification_token"]

    verify = client.post("/api/auth/verify-email", json={"token": token})
    assert verify.status_code == 200, verify.text

    login = client.post(
        "/api/auth/login",
        json={"email": "priya.sharma@gmail.com", "password": "StrongPassword123"},
    )
    assert login.status_code == 200, login.text
    access_token = login.json()["access_token"]
    return {"Authorization": f"Bearer {access_token}"}

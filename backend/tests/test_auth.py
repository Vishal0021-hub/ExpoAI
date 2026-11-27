"""Authentication and JWT endpoint tests."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.database.seed import seed_database
from backend.app.database.session import Base, get_db
from backend.app.main import app

PROJECT_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture()
def auth_client(tmp_path: Path):
    db_path = tmp_path / "auth_expoai.db"
    engine = create_engine(
        f"sqlite:///{db_path.as_posix()}", connect_args={"check_same_thread": False}
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        seed_database(db, PROJECT_ROOT)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as tc:
        yield tc
    app.dependency_overrides.clear()


def test_auth_login_and_registration(auth_client: TestClient) -> None:
    # 1. Successful login with seeded demo account
    res = auth_client.post(
        "/api/v1/auth/login",
        json={"email": "lead.analyst@expoai.in", "password": "expoai123!"},
    )
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert data["user"]["full_name"] == "Captain Rajesh Sharma"
    assert data["user"]["role"] == "Lead Chartering Analyst"

    # 2. Failed login with wrong password
    bad = auth_client.post(
        "/api/v1/auth/login",
        json={"email": "lead.analyst@expoai.in", "password": "wrongpassword"},
    )
    assert bad.status_code == 401

    # 3. Register a new user
    reg = auth_client.post(
        "/api/v1/auth/register",
        json={
            "email": "chennai.agent@expoai.in",
            "password": "securepassword99!",
            "full_name": "S. Murugan",
            "role": "Port Agent",
            "organization": "Chennai Coal & Iron Logistics",
        },
    )
    assert reg.status_code == 200
    assert reg.json()["user"]["email"] == "chennai.agent@expoai.in"

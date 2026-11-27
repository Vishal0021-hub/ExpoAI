"""Unit and integration tests for Phase 5 FastAPI & Phase 6 SQLAlchemy/Alembic."""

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
def client(tmp_path: Path):
    db_path = tmp_path / "test_expoai.db"
    engine = create_engine(f"sqlite:///{db_path.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        seed_database(db, PROJECT_ROOT)
        # Verify idempotency: second seed inserts 0 duplicate rows
        counts2 = seed_database(db, PROJECT_ROOT)
        assert all(v == 0 for v in counts2.values())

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


def test_health_and_reference_endpoints(client: TestClient) -> None:
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json()["database_connected"] is True

    commodities = client.get("/api/v1/commodities")
    assert commodities.status_code == 200
    codes = {c["code"] for c in commodities.json()}
    assert {"coal_australia", "coal_south_africa", "iron_ore"}.issubset(codes)

    ports = client.get("/api/v1/ports")
    assert ports.status_code == 200
    assert len(ports.json()) == 3


def test_history_and_metrics_endpoints(client: TestClient) -> None:
    ch = client.get("/api/v1/commodities/history?commodity=coal_australia&limit=12")
    assert ch.status_code == 200
    assert ch.json()["count"] == 12

    fh = client.get("/api/v1/freight/history?limit=12")
    assert fh.status_code == 200
    assert fh.json()["label"] == "Freight Index Proxy (US Deep Sea Freight PPI)"
    assert fh.json()["count"] == 12

    metrics = client.get("/api/v1/models/metrics")
    assert metrics.status_code == 200
    assert len(metrics.json()) >= 8

    bad = client.get("/api/v1/commodities/history?commodity=nonexistent")
    assert bad.status_code == 404


def test_forecast_and_procurement_endpoints(client: TestClient) -> None:
    fc = client.post(
        "/api/v1/forecast/commodity",
        json={"target_key": "coal_australia", "horizon_months": 6},
    )
    assert fc.status_code == 200
    assert len(fc.json()["forecasts"]) == 6

    ff = client.post("/api/v1/forecast/freight", json={"horizon_months": 3})
    assert ff.status_code == 200
    assert ff.json()["model_name"] == "arima"
    assert len(ff.json()["forecasts"]) == 3

    results = client.get("/api/v1/forecast/results?limit=5")
    assert results.status_code == 200
    assert len(results.json()) >= 2

    proc = client.post(
        "/api/v1/procurement/calculate",
        json={
            "commodity_code": "coal_australia",
            "port_code": "INPRT",
            "cargo_quantity_mt": 50000,
            "freight_rate_usd_per_mt": 18.5,
            "port_handling_usd_per_mt": 4.0,
            "other_charges_usd": 25000,
            "usd_inr_rate": 84.0,
        },
    )
    assert proc.status_code == 200
    body = proc.json()
    assert len(body["scenarios"]) == 3
    assert len(body["assumptions_and_disclaimers"]) >= 2
    assert body["scenarios"][0]["central"]["total_landed_cost_inr"] is not None

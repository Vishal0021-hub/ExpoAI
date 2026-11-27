"""Phase 8 & Phase 9 End-to-End Integration and Procurement QA tests."""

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
def e2e_client(tmp_path: Path):
    db_path = tmp_path / "e2e_expoai.db"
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


def test_deterministic_procurement_math_and_uncertainty_bands(e2e_client: TestClient) -> None:
    payload = {
        "commodity_code": "coal_australia",
        "port_code": "INPRT",
        "cargo_quantity_mt": 10000,
        "commodity_price_usd_per_mt": 120.0,
        "freight_rate_usd_per_mt": 20.0,
        "port_handling_usd_per_mt": 5.0,
        "other_charges_usd": 10000.0,
        "usd_inr_rate": 85.0,
    }
    res = e2e_client.post("/api/v1/procurement/calculate", json=payload)
    assert res.status_code == 200
    body = res.json()

    # Exact deterministic check for Spot (Now):
    # Commodity = 10000 * 120 = 1,200,000
    # Freight = 10000 * 20 = 200,000
    # Additional = 10000 * 5 + 10000 = 60,000
    # Total = 1,460,000 USD; INR = 1,460,000 * 85 = 124,100,000
    now = body["scenarios"][0]["central"]
    assert now["commodity_cost_usd"] == 1200000.0
    assert now["freight_cost_usd"] == 200000.0
    assert now["additional_costs_usd"] == 60000.0
    assert now["total_landed_cost_usd"] == 1460000.0
    assert now["total_landed_cost_inr"] == 124100000.0

    for sc in body["scenarios"]:
        assert sc["low_band"]["total_landed_cost_usd"] <= sc["central"]["total_landed_cost_usd"]
        assert sc["central"]["total_landed_cost_usd"] <= sc["high_band"]["total_landed_cost_usd"]

    assert any("user-provided assumption" in a for a in body["assumptions_and_disclaimers"])
    assert any("Cost structure now:" in i for i in body["decision_insights"])


def test_invalid_inputs_and_no_future_leakage_e2e(e2e_client: TestClient) -> None:
    # Negative cargo quantity -> 422 validation error
    bad_qty = e2e_client.post(
        "/api/v1/procurement/calculate",
        json={"cargo_quantity_mt": -100, "freight_rate_usd_per_mt": 15.0},
    )
    assert bad_qty.status_code == 422

    # Unknown model name -> 400
    bad_model = e2e_client.post(
        "/api/v1/forecast/freight",
        json={"model_name": "invalid_model", "horizon_months": 3},
    )
    assert bad_model.status_code == 400

    # Forecast dates must be strictly after train_cutoff_date (no leakage)
    fc = e2e_client.post(
        "/api/v1/forecast/commodity",
        json={"target_key": "coal_australia", "model_name": "arima", "horizon_months": 6},
    )
    assert fc.status_code == 200
    data = fc.json()
    for pt in data["forecasts"]:
        assert pt["forecast_date"] > data["train_cutoff_date"]

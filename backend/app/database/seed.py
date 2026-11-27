"""Idempotent database seed script loading processed datasets, ports, and metrics."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.database.session import Base, SessionLocal, engine
from backend.app.models.entities import (
    Commodity,
    EconomicIndicator,
    FreightIndex,
    HistoricalPrice,
    ModelMetric,
    Port,
    User,
)
from backend.app.services.auth_service import hash_password

COMMODITY_CATALOG = [
    {
        "code": "coal_australia",
        "name": "Coal, Australian",
        "unit": "$/mt",
        "source_name": "World Bank Pink Sheet",
        "csv": "coal_australia_monthly.csv",
    },
    {
        "code": "coal_south_africa",
        "name": "Coal, South African",
        "unit": "$/mt",
        "source_name": "World Bank Pink Sheet",
        "csv": "coal_south_africa_monthly.csv",
    },
    {
        "code": "iron_ore",
        "name": "Iron ore, cfr spot",
        "unit": "$/dmtu",
        "source_name": "World Bank Pink Sheet",
        "csv": "iron_ore_monthly.csv",
    },
]


def seed_database(db: Session, project_root: Path) -> dict[str, int]:
    """Seed commodities, prices, freight proxy, Brent, ports, and model metrics."""
    proc_dir = project_root / "data" / "processed"
    raw_dir = project_root / "data" / "raw"
    eval_path = project_root / "ml" / "evaluation" / "evaluation_results.json"

    counts = {"commodities": 0, "prices": 0, "freight": 0, "indicators": 0, "ports": 0, "metrics": 0, "users": 0}

    # 0. Demo user accounts
    default_users = [
        ("lead.analyst@expoai.in", "Lead Chartering Analyst", "Captain Rajesh Sharma", "Paradip Bulk Terminal Operations"),
        ("procurement.exec@expoai.in", "Procurement Director", "Ananya Deshmukh", "Vizag Port Minerals & Logistics"),
    ]
    for email, role, full_name, org in default_users:
        existing_u = db.scalar(select(User).where(User.email == email))
        if existing_u is None:
            db.add(
                User(
                    email=email,
                    full_name=full_name,
                    role=role,
                    organization=org,
                    hashed_password=hash_password("expoai123!"),
                )
            )
            counts["users"] += 1

    # 1. Commodities & historical prices
    for item in COMMODITY_CATALOG:
        commodity = db.scalar(select(Commodity).where(Commodity.code == item["code"]))
        if commodity is None:
            commodity = Commodity(
                code=item["code"],
                name=item["name"],
                unit=item["unit"],
                source_name=item["source_name"],
            )
            db.add(commodity)
            db.flush()
            counts["commodities"] += 1

        existing_dates = set(
            db.scalars(
                select(HistoricalPrice.date).where(HistoricalPrice.commodity_id == commodity.id)
            ).all()
        )
        df = pd.read_csv(proc_dir / item["csv"])
        new_rows = []
        for row in df.itertuples(index=False):
            dt = date.fromisoformat(str(row.date))
            if dt not in existing_dates:
                new_rows.append(
                    HistoricalPrice(commodity_id=commodity.id, date=dt, value=float(row.value))
                )
        if new_rows:
            db.add_all(new_rows)
            counts["prices"] += len(new_rows)

    # 2. Freight Index Proxy
    freight_csv = proc_dir / "freight_proxy_monthly.csv"
    if freight_csv.exists():
        existing_f_dates = set(
            db.scalars(
                select(FreightIndex.date).where(FreightIndex.series_id == "PCU483111483111")
            ).all()
        )
        fdf = pd.read_csv(freight_csv)
        new_f = [
            FreightIndex(
                series_id="PCU483111483111",
                label="Freight Index Proxy (US Deep Sea Freight PPI)",
                unit="Index (Jun 1988 = 100)",
                date=date.fromisoformat(str(r.date)),
                value=float(r.value),
            )
            for r in fdf.itertuples(index=False)
            if date.fromisoformat(str(r.date)) not in existing_f_dates
        ]
        if new_f:
            db.add_all(new_f)
            counts["freight"] += len(new_f)

    # 3. Economic indicator (Brent Crude from World Bank Pink Sheet)
    brent_csv = proc_dir / "crude_oil_brent_monthly.csv"
    if brent_csv.exists():
        existing_b_dates = set(
            db.scalars(
                select(EconomicIndicator.date).where(EconomicIndicator.series_id == "WB_BRENT")
            ).all()
        )
        bdf = pd.read_csv(brent_csv)
        new_b = [
            EconomicIndicator(
                series_id="WB_BRENT",
                name="Crude oil, Brent",
                unit="$/bbl",
                date=date.fromisoformat(str(r.date)),
                value=float(r.value),
            )
            for r in bdf.itertuples(index=False)
            if date.fromisoformat(str(r.date)) not in existing_b_dates
        ]
        if new_b:
            db.add_all(new_b)
            counts["indicators"] += len(new_b)

    # 4. Indian East Coast Ports
    ports_json = raw_dir / "indian_ports_east_coast.json"
    if ports_json.exists():
        ports_data = json.loads(ports_json.read_text(encoding="utf-8"))
        for p in ports_data:
            exists = db.scalar(select(Port).where(Port.port_code == p["port_code"]))
            if exists is None:
                db.add(
                    Port(
                        port_code=p["port_code"],
                        port_name=p["port_name"],
                        short_name=p["short_name"],
                        state=p["state"],
                        coast=p["coast"],
                        latitude=float(p["latitude"]),
                        longitude=float(p["longitude"]),
                        major_bulk_commodities_json=json.dumps(p["major_bulk_commodities"]),
                        cargo_handling_context=p["cargo_handling_context"],
                        source_url=p["source_url"],
                    )
                )
                counts["ports"] += 1

    # 5. Model evaluation metrics
    if eval_path.exists():
        eval_data = json.loads(eval_path.read_text(encoding="utf-8"))
        for target_key, tdata in eval_data.get("targets", {}).items():
            selected_model = tdata.get("selected_model")
            for model_name, mdata in tdata.get("models", {}).items():
                is_sel = model_name == selected_model
                beats_naive = bool(mdata.get("beats_naive_rmse", False))
                entries = [("overall", mdata["overall"])] + list(mdata["by_horizon"].items())
                for horizon_key, hmetrics in entries:
                    existing_m = db.scalar(
                        select(ModelMetric).where(
                            ModelMetric.target_key == target_key,
                            ModelMetric.model_name == model_name,
                            ModelMetric.horizon == horizon_key,
                        )
                    )
                    if existing_m is None:
                        db.add(
                            ModelMetric(
                                target_key=target_key,
                                model_name=model_name,
                                horizon=horizon_key,
                                mae=float(hmetrics["mae"]),
                                rmse=float(hmetrics["rmse"]),
                                mape_pct=hmetrics.get("mape_pct"),
                                beats_naive_rmse=beats_naive,
                                is_selected=is_sel,
                            )
                        )
                        counts["metrics"] += 1

    db.commit()
    return counts


def main() -> None:
    Base.metadata.create_all(bind=engine)
    settings = get_settings()
    with SessionLocal() as db:
        counts = seed_database(db, settings.project_root)
    print(f"[Seed] Inserted: {counts}")


if __name__ == "__main__":
    main()

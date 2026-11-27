"""Service layer for historical commodities, freight proxy, ports, and model metrics."""

from __future__ import annotations

import json
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.entities import (
    Commodity,
    FreightIndex,
    HistoricalPrice,
    ModelMetric,
    Port,
)


def list_commodities(db: Session) -> list[dict]:
    rows = db.scalars(select(Commodity).order_by(Commodity.id)).all()
    return [
        {
            "code": r.code,
            "name": r.name,
            "unit": r.unit,
            "source_name": r.source_name,
        }
        for r in rows
    ]


def get_commodity_history(
    db: Session,
    commodity_code: str,
    start_date: date | None = None,
    end_date: date | None = None,
    limit: int = 240,
) -> dict:
    commodity = db.scalar(select(Commodity).where(Commodity.code == commodity_code))
    if commodity is None:
        raise ValueError(f"Unknown commodity code: {commodity_code}")

    stmt = select(HistoricalPrice).where(HistoricalPrice.commodity_id == commodity.id)
    if start_date is not None:
        stmt = stmt.where(HistoricalPrice.date >= start_date)
    if end_date is not None:
        stmt = stmt.where(HistoricalPrice.date <= end_date)
    stmt = stmt.order_by(HistoricalPrice.date.desc()).limit(limit)

    rows = list(reversed(db.scalars(stmt).all()))
    return {
        "commodity_code": commodity.code,
        "commodity_name": commodity.name,
        "unit": commodity.unit,
        "count": len(rows),
        "data": [{"date": r.date.isoformat(), "value": r.value} for r in rows],
    }


def get_freight_history(
    db: Session,
    start_date: date | None = None,
    end_date: date | None = None,
    limit: int = 240,
) -> dict:
    stmt = select(FreightIndex).where(FreightIndex.series_id == "PCU483111483111")
    if start_date is not None:
        stmt = stmt.where(FreightIndex.date >= start_date)
    if end_date is not None:
        stmt = stmt.where(FreightIndex.date <= end_date)
    stmt = stmt.order_by(FreightIndex.date.desc()).limit(limit)

    rows = list(reversed(db.scalars(stmt).all()))
    label = rows[0].label if rows else "Freight Index Proxy (US Deep Sea Freight PPI)"
    unit = rows[0].unit if rows else "Index (Jun 1988 = 100)"
    return {
        "series_id": "PCU483111483111",
        "label": label,
        "unit": unit,
        "count": len(rows),
        "data": [{"date": r.date.isoformat(), "value": r.value} for r in rows],
    }


def list_ports(db: Session) -> list[dict]:
    rows = db.scalars(select(Port).order_by(Port.id)).all()
    return [
        {
            "port_code": r.port_code,
            "port_name": r.port_name,
            "short_name": r.short_name,
            "state": r.state,
            "coast": r.coast,
            "latitude": r.latitude,
            "longitude": r.longitude,
            "major_bulk_commodities": json.loads(r.major_bulk_commodities_json),
            "cargo_handling_context": r.cargo_handling_context,
            "source_url": r.source_url,
        }
        for r in rows
    ]


def list_model_metrics(db: Session, target_key: str | None = None) -> list[dict]:
    stmt = select(ModelMetric)
    if target_key:
        stmt = stmt.where(ModelMetric.target_key == target_key)
    stmt = stmt.order_by(ModelMetric.target_key, ModelMetric.model_name, ModelMetric.horizon)
    rows = db.scalars(stmt).all()
    return [
        {
            "target_key": r.target_key,
            "model_name": r.model_name,
            "horizon": r.horizon,
            "mae": r.mae,
            "rmse": r.rmse,
            "mape_pct": r.mape_pct,
            "beats_naive_rmse": r.beats_naive_rmse,
            "is_selected": r.is_selected,
        }
        for r in rows
    ]

"""Forecast service loading trained ML artifacts and persisting forecast runs."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

import joblib
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.entities import ForecastRun, ForecastValue, ModelMetric
from ml.forecasting.base import SUPPORTED_MODELS, predict_horizons


def _resolve_selected_model(db: Session, target_key: str) -> str:
    selected = db.scalar(
        select(ModelMetric.model_name).where(
            ModelMetric.target_key == target_key,
            ModelMetric.horizon == "overall",
            ModelMetric.is_selected.is_(True),
        )
    )
    if selected:
        return selected
    return "arima" if target_key == "freight_proxy" else "naive"


def generate_and_persist_forecast(
    db: Session,
    project_root: Path,
    target_type: str,
    target_key: str,
    model_name: str | None,
    horizon_months: int,
) -> dict:
    """Load trained model artifact, generate 1..horizon_months forecast, and persist."""
    chosen_model = model_name or _resolve_selected_model(db, target_key)
    if chosen_model not in SUPPORTED_MODELS:
        raise ValueError(f"Unsupported model '{chosen_model}'. Choose from {SUPPORTED_MODELS}.")

    model_dir = project_root / "ml" / "artifacts" / target_key / chosen_model
    model_path = model_dir / "model.joblib"
    meta_path = model_dir / "metadata.json"
    if not model_path.exists() or not meta_path.exists():
        raise FileNotFoundError(
            f"Trained model artifact not found for target='{target_key}', model='{chosen_model}'."
        )

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    artifact = joblib.load(model_path)
    points = predict_horizons(artifact, max_horizon=horizon_months)

    run = ForecastRun(
        target_type=target_type,
        target_key=target_key,
        model_name=chosen_model,
        train_cutoff_date=meta["train_cutoff_date"],
        data_version=meta.get("data_version", "unknown"),
    )
    db.add(run)
    db.flush()

    for pt in points:
        db.add(
            ForecastValue(
                run_id=run.id,
                horizon_month=pt.horizon_month,
                forecast_date=pt.forecast_date,
                predicted_value=pt.predicted_value,
                lower_bound=pt.lower_bound,
                upper_bound=pt.upper_bound,
            )
        )
    db.commit()
    db.refresh(run)

    return {
        "run_id": run.id,
        "target_type": target_type,
        "target_key": target_key,
        "target_label": meta["target_label"],
        "unit": meta["unit"],
        "model_name": chosen_model,
        "train_cutoff_date": meta["train_cutoff_date"],
        "forecasts": [asdict(pt) for pt in points],
    }


def list_recent_forecast_runs(db: Session, limit: int = 10) -> list[dict]:
    runs = db.scalars(select(ForecastRun).order_by(ForecastRun.id.desc()).limit(limit)).all()
    results: list[dict] = []
    for r in runs:
        vals = db.scalars(
            select(ForecastValue)
            .where(ForecastValue.run_id == r.id)
            .order_by(ForecastValue.horizon_month)
        ).all()
        results.append(
            {
                "run_id": r.id,
                "target_type": r.target_type,
                "target_key": r.target_key,
                "model_name": r.model_name,
                "train_cutoff_date": r.train_cutoff_date,
                "created_at": r.created_at.isoformat(),
                "forecasts": [
                    {
                        "horizon_month": v.horizon_month,
                        "forecast_date": v.forecast_date,
                        "predicted_value": v.predicted_value,
                        "lower_bound": v.lower_bound,
                        "upper_bound": v.upper_bound,
                    }
                    for v in vals
                ],
            }
        )
    return results

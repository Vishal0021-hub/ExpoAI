"""Shared chronological time-series forecasting utilities (Naive, ARIMA, SARIMA, Prophet).

Used independently by freight and commodity forecasting pipelines without
duplicating model-fitting, interval extraction, or artifact persistence logic.
"""

from __future__ import annotations

import json
import warnings
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from prophet import Prophet
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.statespace.sarimax import SARIMAX

SUPPORTED_MODELS = ("naive", "arima", "sarima", "prophet")
HORIZONS = (1, 3, 6)


@dataclass(frozen=True)
class ForecastPoint:
    """Single monthly forecast step with central estimate and 95% interval."""

    horizon_month: int
    forecast_date: str
    predicted_value: float
    lower_bound: float
    upper_bound: float


def load_monthly_series(csv_path: Path) -> pd.DataFrame:
    """Load a processed monthly CSV and ensure chronological order."""
    df = pd.read_csv(csv_path, parse_dates=["date"])
    df = df.dropna(subset=["value"]).sort_values("date").reset_index(drop=True)
    return df[["date", "value"]]


def chronological_split(
    df: pd.DataFrame,
    test_months: int = 12,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split a time series chronologically without random shuffling."""
    if len(df) <= test_months + 24:
        raise ValueError("Series too short for chronological split.")
    train = df.iloc[:-test_months].copy().reset_index(drop=True)
    test = df.iloc[-test_months:].copy().reset_index(drop=True)
    return train, test


def _future_month_starts(last_date: pd.Timestamp, steps: int) -> list[str]:
    dates = pd.date_range(last_date + pd.offsets.MonthBegin(1), periods=steps, freq="MS")
    return [str(d.date()) for d in dates]


def fit_model(
    train_df: pd.DataFrame,
    model_name: str,
    params: dict[str, Any] | None = None,
) -> tuple[Any, dict[str, Any]]:
    """Fit a named time-series model on chronological training data."""
    y = train_df["value"].astype(float).reset_index(drop=True)
    last_date = pd.Timestamp(train_df["date"].iloc[-1])

    if model_name == "naive":
        # Random-walk naive: last observed value; residual std for 95% normal interval
        diffs = y.diff().dropna()
        sigma = float(diffs.std(ddof=1)) if len(diffs) > 1 else float(y.std(ddof=1))
        artifact = {
            "model_type": "naive",
            "last_value": float(y.iloc[-1]),
            "last_date": str(last_date.date()),
            "step_sigma": max(sigma, 1e-6),
        }
        return artifact, {"strategy": "last_observation_carry_forward"}

    if model_name == "arima":
        order = tuple((params or {}).get("order", (1, 1, 1)))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fitted = ARIMA(y, order=order).fit()
        artifact = {
            "model_type": "arima",
            "fitted_model": fitted,
            "last_date": str(last_date.date()),
        }
        return artifact, {"order": list(order)}

    if model_name == "sarima":
        order = tuple((params or {}).get("order", (1, 1, 1)))
        seasonal_order = tuple((params or {}).get("seasonal_order", (1, 0, 1, 12)))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fitted = SARIMAX(
                y,
                order=order,
                seasonal_order=seasonal_order,
                enforce_stationarity=False,
                enforce_invertibility=False,
            ).fit(disp=False)
        artifact = {
            "model_type": "sarima",
            "fitted_model": fitted,
            "last_date": str(last_date.date()),
        }
        return artifact, {"order": list(order), "seasonal_order": list(seasonal_order)}

    if model_name == "prophet":
        prophet_df = train_df.rename(columns={"date": "ds", "value": "y"})[["ds", "y"]]
        changepoint_prior = float((params or {}).get("changepoint_prior_scale", 0.05))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            m = Prophet(
                yearly_seasonality=True,
                weekly_seasonality=False,
                daily_seasonality=False,
                interval_width=0.95,
                changepoint_prior_scale=changepoint_prior,
            )
            m.fit(prophet_df)
        artifact = {
            "model_type": "prophet",
            "fitted_model": m,
            "last_date": str(last_date.date()),
        }
        return artifact, {
            "yearly_seasonality": True,
            "interval_width": 0.95,
            "changepoint_prior_scale": changepoint_prior,
        }

    raise ValueError(f"Unsupported model_name: {model_name}")


def predict_horizons(
    artifact: dict[str, Any],
    max_horizon: int = 6,
) -> list[ForecastPoint]:
    """Generate 1..max_horizon monthly forecasts with 95% prediction intervals."""
    model_type = artifact["model_type"]
    last_date = pd.Timestamp(artifact["last_date"])
    future_dates = _future_month_starts(last_date, max_horizon)

    if model_type == "naive":
        last_val = float(artifact["last_value"])
        sigma = float(artifact["step_sigma"])
        points: list[ForecastPoint] = []
        for h, dt_str in enumerate(future_dates, start=1):
            half_width = 1.96 * sigma * np.sqrt(h)
            points.append(
                ForecastPoint(
                    horizon_month=h,
                    forecast_date=dt_str,
                    predicted_value=round(last_val, 4),
                    lower_bound=round(max(0.0, last_val - half_width), 4),
                    upper_bound=round(last_val + half_width, 4),
                )
            )
        return points

    if model_type in {"arima", "sarima"}:
        fitted = artifact["fitted_model"]
        fc = fitted.get_forecast(steps=max_horizon)
        mean_vals = fc.predicted_mean.to_numpy()
        conf_int = fc.conf_int(alpha=0.05).to_numpy()
        points = []
        for h, dt_str in enumerate(future_dates, start=1):
            pred = float(mean_vals[h - 1])
            low = float(conf_int[h - 1, 0])
            high = float(conf_int[h - 1, 1])
            points.append(
                ForecastPoint(
                    horizon_month=h,
                    forecast_date=dt_str,
                    predicted_value=round(pred, 4),
                    lower_bound=round(max(0.0, min(low, pred)), 4),
                    upper_bound=round(max(high, pred), 4),
                )
            )
        return points

    if model_type == "prophet":
        m: Prophet = artifact["fitted_model"]
        future = pd.DataFrame({"ds": pd.to_datetime(future_dates)})
        fc = m.predict(future)
        points = []
        for h, row in enumerate(fc.itertuples(index=False), start=1):
            pred = float(row.yhat)
            low = float(row.yhat_lower)
            high = float(row.yhat_upper)
            points.append(
                ForecastPoint(
                    horizon_month=h,
                    forecast_date=str(pd.Timestamp(row.ds).date()),
                    predicted_value=round(pred, 4),
                    lower_bound=round(max(0.0, min(low, pred)), 4),
                    upper_bound=round(max(high, pred), 4),
                )
            )
        return points

    raise ValueError(f"Unsupported artifact model_type: {model_type}")


def train_and_save_target_models(
    target_key: str,
    target_label: str,
    unit: str,
    processed_csv: Path,
    artifacts_dir: Path,
    test_months: int = 12,
    models: tuple[str, ...] = SUPPORTED_MODELS,
) -> dict[str, Any]:
    """Train all candidate models on chronological train split and save artifacts."""
    df = load_monthly_series(processed_csv)
    train_df, test_df = chronological_split(df, test_months=test_months)
    cutoff_date = str(pd.Timestamp(train_df["date"].iloc[-1]).date())

    target_dir = artifacts_dir / target_key
    target_dir.mkdir(parents=True, exist_ok=True)

    summary: dict[str, Any] = {
        "target_key": target_key,
        "target_label": target_label,
        "unit": unit,
        "train_cutoff_date": cutoff_date,
        "train_observations": int(len(train_df)),
        "holdout_test_observations": int(len(test_df)),
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "models": {},
    }

    for model_name in models:
        artifact, used_params = fit_model(train_df, model_name=model_name)
        forecasts = predict_horizons(artifact, max_horizon=6)

        model_dir = target_dir / model_name
        model_dir.mkdir(parents=True, exist_ok=True)
        model_path = model_dir / "model.joblib"
        joblib.dump(artifact, model_path)

        meta = {
            "target_key": target_key,
            "target_label": target_label,
            "unit": unit,
            "model_name": model_name,
            "parameters": used_params,
            "train_cutoff_date": cutoff_date,
            "train_observations": int(len(train_df)),
            "data_version": processed_csv.name,
            "trained_at_utc": datetime.now(timezone.utc).isoformat(),
            "artifact_path": str(model_path.as_posix()),
            "sample_forecasts_1_3_6m": [
                asdict(p) for p in forecasts if p.horizon_month in HORIZONS
            ],
        }
        (model_dir / "metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        summary["models"][model_name] = meta

    (target_dir / "training_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    return summary

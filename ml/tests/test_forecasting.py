"""Tests for Phase 3 independent Freight and Commodity forecasting pipelines."""

from __future__ import annotations

import json
from pathlib import Path

import joblib

from ml.forecasting.base import SUPPORTED_MODELS, predict_horizons

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_freight_and_commodity_artifacts_reload_and_predict() -> None:
    artifacts_root = PROJECT_ROOT / "ml" / "artifacts"
    for target in ("freight_proxy", "coal_australia"):
        target_dir = artifacts_root / target
        assert (target_dir / "training_summary.json").exists()

        for model_name in SUPPORTED_MODELS:
            model_dir = target_dir / model_name
            model_path = model_dir / "model.joblib"
            meta_path = model_dir / "metadata.json"
            assert model_path.exists(), f"Missing artifact: {model_path}"
            assert meta_path.exists(), f"Missing metadata: {meta_path}"

            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            assert meta["train_cutoff_date"] < "2026-10-01"

            loaded = joblib.load(model_path)
            forecasts = predict_horizons(loaded, max_horizon=6)
            assert len(forecasts) == 6
            for pt in forecasts:
                assert pt.lower_bound <= pt.predicted_value <= pt.upper_bound
                assert pt.forecast_date > meta["train_cutoff_date"]

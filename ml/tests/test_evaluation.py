"""Tests for Phase 4 walk-forward model evaluation."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from ml.evaluation.walk_forward import compute_mae, compute_mape, compute_rmse

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_metric_functions_and_zero_guard() -> None:
    yt = np.array([10.0, 20.0, 30.0])
    yp = np.array([12.0, 18.0, 33.0])
    assert abs(compute_mae(yt, yp) - (2.0 + 2.0 + 3.0) / 3.0) < 1e-9
    assert abs(compute_rmse(yt, yp) - np.sqrt((4.0 + 4.0 + 9.0) / 3.0)) < 1e-9
    assert compute_mape(yt, yp) is not None
    assert compute_mape(np.array([0.0, 10.0]), np.array([1.0, 10.0])) is None


def test_evaluation_outputs_exist_and_compare_against_naive() -> None:
    eval_json = PROJECT_ROOT / "ml" / "evaluation" / "evaluation_results.json"
    eval_md = PROJECT_ROOT / "docs" / "MODEL_EVALUATION.md"
    assert eval_json.exists(), "evaluation_results.json must exist."
    assert eval_md.exists(), "docs/MODEL_EVALUATION.md must exist."

    data = json.loads(eval_json.read_text(encoding="utf-8"))
    for target in ("freight_proxy", "coal_australia"):
        tdata = data["targets"][target]
        assert tdata["rolling_origins"] >= 10
        assert tdata["selected_model"] in {"naive", "arima", "sarima", "prophet"}
        for m in ("naive", "arima", "sarima", "prophet"):
            assert m in tdata["models"]
            assert "beats_naive_rmse" in tdata["models"][m]
            for h in ("1m", "3m", "6m"):
                assert h in tdata["models"][m]["by_horizon"]

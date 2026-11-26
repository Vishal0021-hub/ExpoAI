"""Independent Commodity Price forecasting pipeline."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ml.forecasting.base import train_and_save_target_models

COMMODITY_TARGETS = {
    "coal_australia": {
        "label": "Coal, Australian",
        "unit": "$/mt",
        "filename": "coal_australia_monthly.csv",
    },
    "coal_south_africa": {
        "label": "Coal, South African",
        "unit": "$/mt",
        "filename": "coal_south_africa_monthly.csv",
    },
    "iron_ore": {
        "label": "Iron ore, cfr spot",
        "unit": "$/dmtu",
        "filename": "iron_ore_monthly.csv",
    },
}


def run_commodity_training(
    project_root: Path,
    targets: tuple[str, ...] = ("coal_australia",),
) -> dict[str, Any]:
    """Train Naive, ARIMA, SARIMA, and Prophet models for selected commodities."""
    results: dict[str, Any] = {}
    for key in targets:
        cfg = COMMODITY_TARGETS[key]
        results[key] = train_and_save_target_models(
            target_key=key,
            target_label=cfg["label"],
            unit=cfg["unit"],
            processed_csv=project_root / "data" / "processed" / cfg["filename"],
            artifacts_dir=project_root / "ml" / "artifacts",
            test_months=12,
        )
    return results


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[3]
    res = run_commodity_training(root, targets=("coal_australia",))
    for k, v in res.items():
        print(
            f"[Commodity Training: {k}] Trained {list(v['models'].keys())} "
            f"(cutoff={v['train_cutoff_date']})"
        )

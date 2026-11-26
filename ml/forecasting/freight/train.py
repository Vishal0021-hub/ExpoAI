"""Independent Freight Benchmark forecasting pipeline."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ml.forecasting.base import train_and_save_target_models


def run_freight_training(project_root: Path) -> dict[str, Any]:
    """Train Naive, ARIMA, SARIMA, and Prophet models for Freight Index Proxy."""
    return train_and_save_target_models(
        target_key="freight_proxy",
        target_label="Freight Index Proxy (US Deep Sea Freight PPI)",
        unit="Index (Jun 1988 = 100)",
        processed_csv=project_root / "data" / "processed" / "freight_proxy_monthly.csv",
        artifacts_dir=project_root / "ml" / "artifacts",
        test_months=12,
    )


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[3]
    res = run_freight_training(root)
    print(
        f"[Freight Training] Trained {list(res['models'].keys())} "
        f"(cutoff={res['train_cutoff_date']})"
    )

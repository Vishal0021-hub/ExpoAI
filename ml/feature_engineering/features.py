"""Leakage-safe feature engineering for monthly time-series forecasting.

Every lag, rolling statistic, and percentage change for row t is computed
strictly from observations at t-1 or earlier. Calendar features (month, quarter)
are deterministic functions of the timestamp t.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


def build_lagged_features(
    df: pd.DataFrame,
    date_col: str = "date",
    value_col: str = "value",
    lags: tuple[int, ...] = (1, 2, 3, 6, 12),
    rolling_windows: tuple[int, ...] = (3, 6, 12),
) -> pd.DataFrame:
    """Build strictly causal lag, rolling, pct-change, and calendar features."""
    out = df[[date_col, value_col]].copy()
    out[date_col] = pd.to_datetime(out[date_col])
    out = out.sort_values(date_col).reset_index(drop=True)

    s = out[value_col].astype(float)
    past_s = s.shift(1)

    for lag in lags:
        out[f"lag_{lag}"] = s.shift(lag)

    for win in rolling_windows:
        out[f"roll_mean_{win}"] = past_s.rolling(window=win, min_periods=win).mean()
        out[f"roll_std_{win}"] = past_s.rolling(window=win, min_periods=win).std()

    out["pct_change_1m_lag1"] = past_s.pct_change(periods=1)
    out["pct_change_3m_lag1"] = past_s.pct_change(periods=3)
    out["pct_change_12m_lag1"] = past_s.pct_change(periods=12)

    month = out[date_col].dt.month
    out["month"] = month
    out["quarter"] = out[date_col].dt.quarter
    out["month_sin"] = np.sin(2 * np.pi * month / 12.0)
    out["month_cos"] = np.cos(2 * np.pi * month / 12.0)

    return out


def run_feature_engineering(project_root: Path) -> dict[str, str]:
    """Generate leakage-safe feature datasets for MVP targets."""
    proc_dir = project_root / "data" / "processed"
    targets = {
        "coal_australia": proc_dir / "coal_australia_monthly.csv",
        "freight_proxy": proc_dir / "freight_proxy_monthly.csv",
    }
    outputs: dict[str, str] = {}
    for name, src_path in targets.items():
        df = pd.read_csv(src_path)
        feat_df = build_lagged_features(df, date_col="date", value_col="value")
        out_path = proc_dir / f"features_{name}.csv"
        feat_df.to_csv(out_path, index=False)
        outputs[name] = str(out_path.as_posix())
    return outputs


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    res = run_feature_engineering(root)
    print(f"[Features] Generated: {list(res.keys())}")

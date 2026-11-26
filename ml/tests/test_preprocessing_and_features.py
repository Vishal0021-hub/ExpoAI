"""Tests for Phase 2 preprocessing, EDA outputs, and leakage-safe features."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from ml.feature_engineering.features import build_lagged_features

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_processed_datasets_exist_and_have_no_duplicates() -> None:
    proc_dir = PROJECT_ROOT / "data" / "processed"
    for fname in [
        "monthly_market_data.csv",
        "coal_australia_monthly.csv",
        "freight_proxy_monthly.csv",
        "iron_ore_monthly.csv",
    ]:
        fpath = proc_dir / fname
        assert fpath.exists(), f"Missing processed file: {fpath}"
        df = pd.read_csv(fpath)
        assert not df.empty
        assert df["date"].duplicated().sum() == 0
        assert pd.to_datetime(df["date"]).is_monotonic_increasing


def test_feature_engineering_has_no_future_leakage() -> None:
    dates = pd.date_range("2020-01-01", periods=30, freq="MS")
    df_orig = pd.DataFrame({"date": dates, "value": [100.0 + i for i in range(30)]})
    df_perturbed = df_orig.copy()
    # Perturb future observation at index 20
    df_perturbed.loc[20, "value"] = 99999.0

    f_orig = build_lagged_features(df_orig)
    f_pert = build_lagged_features(df_perturbed)

    feature_cols = [c for c in f_orig.columns if c not in {"date", "value"}]
    # All features at row 20 (forecast origin t=20) and earlier must be 100% identical
    pd.testing.assert_frame_equal(
        f_orig.loc[:20, feature_cols],
        f_pert.loc[:20, feature_cols],
    )
    # And at row 21, lag_1 must reflect the change
    assert f_orig.loc[21, "lag_1"] != f_pert.loc[21, "lag_1"]


def test_eda_charts_generated() -> None:
    out_dir = PROJECT_ROOT / "ml" / "eda" / "outputs"
    expected = [
        "coal_historical_prices.png",
        "iron_ore_historical_prices.png",
        "freight_proxy_trends.png",
        "brent_crude_trends.png",
        "correlation_heatmap.png",
        "monthly_annual_trends.png",
        "eda_summary.json",
    ]
    for name in expected:
        assert (out_dir / name).exists(), f"Missing EDA output: {name}"

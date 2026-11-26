"""Phase 2 preprocessing pipeline for ExpoAI."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


def _detect_outliers_iqr(series: pd.Series) -> dict[str, Any]:
    """Compute IQR-based outlier diagnostics without modifying observations."""
    clean = series.dropna()
    if clean.empty:
        return {"count": 0, "lower_bound": None, "upper_bound": None}
    q1 = float(clean.quantile(0.25))
    q3 = float(clean.quantile(0.75))
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    outliers = clean[(clean < lower) | (clean > upper)]
    return {
        "count": int(len(outliers)),
        "lower_bound": round(lower, 4),
        "upper_bound": round(upper, 4),
    }


def _validate_monthly_series(df: pd.DataFrame, date_col: str, name: str) -> pd.DataFrame:
    """Parse dates, sort chronologically, and verify no duplicate dates."""
    out = df.copy()
    out[date_col] = pd.to_datetime(out[date_col], errors="raise").dt.to_period("M").dt.to_timestamp()
    dup_count = int(out[date_col].duplicated().sum())
    if dup_count > 0:
        raise ValueError(f"Duplicate monthly dates detected in {name}: {dup_count}")
    return out.sort_values(date_col).reset_index(drop=True)


def run_preprocessing(project_root: Path) -> dict[str, Any]:
    """Clean, validate, and align World Bank + Freight proxy monthly datasets."""
    raw_dir = project_root / "data" / "raw"
    proc_dir = project_root / "data" / "processed"
    proc_dir.mkdir(parents=True, exist_ok=True)

    wb_path = raw_dir / "worldbank_pink_sheet_extracted.csv"
    fr_path = raw_dir / "freight_proxy_pcu483111483111.csv"

    wb_raw = pd.read_csv(wb_path)
    fr_raw = pd.read_csv(fr_path)

    wb = _validate_monthly_series(wb_raw, "date", "worldbank_pink_sheet")
    fr = fr_raw.rename(columns={"observation_date": "date", "PCU483111483111": "freight_proxy"})
    fr["freight_proxy"] = pd.to_numeric(fr["freight_proxy"], errors="coerce")
    fr = _validate_monthly_series(fr, "date", "freight_proxy_pcu483111483111")

    numeric_cols_wb = ["coal_australia", "coal_south_africa", "iron_ore", "crude_oil_brent"]
    for col in numeric_cols_wb:
        wb[col] = pd.to_numeric(wb[col], errors="coerce")
        if (wb[col].dropna() < 0).any():
            raise ValueError(f"Negative values found in {col}")

    if (fr["freight_proxy"].dropna() <= 0).any():
        raise ValueError("Non-positive values found in freight_proxy")

    merged = pd.merge(
        wb[["date", *numeric_cols_wb]],
        fr[["date", "freight_proxy"]],
        on="date",
        how="outer",
    ).sort_values("date").reset_index(drop=True)

    merged_out = proc_dir / "monthly_market_data.csv"
    merged.to_csv(merged_out, index=False)

    target_files = {
        "coal_australia": "coal_australia_monthly.csv",
        "coal_south_africa": "coal_south_africa_monthly.csv",
        "iron_ore": "iron_ore_monthly.csv",
        "crude_oil_brent": "crude_oil_brent_monthly.csv",
        "freight_proxy": "freight_proxy_monthly.csv",
    }

    series_diagnostics: dict[str, Any] = {}
    for col, filename in target_files.items():
        sub = merged[["date", col]].dropna(subset=[col]).reset_index(drop=True)
        sub = sub.rename(columns={col: "value"})
        # Check internal monthly gaps (after first valid observation)
        full_idx = pd.date_range(sub["date"].min(), sub["date"].max(), freq="MS")
        internal_missing = int(len(full_idx) - len(sub))
        sub.to_csv(proc_dir / filename, index=False)

        series_diagnostics[col] = {
            "processed_file": str((proc_dir / filename).as_posix()),
            "observations": int(len(sub)),
            "start_date": str(sub["date"].min().date()),
            "end_date": str(sub["date"].max().date()),
            "internal_monthly_gaps": internal_missing,
            "mean": round(float(sub["value"].mean()), 4),
            "std": round(float(sub["value"].std()), 4),
            "min": round(float(sub["value"].min()), 4),
            "max": round(float(sub["value"].max()), 4),
            "outliers_iqr": _detect_outliers_iqr(sub["value"]),
        }

    summary = {
        "master_file": str(merged_out.as_posix()),
        "total_aligned_months": int(len(merged)),
        "date_range": {
            "start": str(merged["date"].min().date()),
            "end": str(merged["date"].max().date()),
        },
        "series": series_diagnostics,
    }

    summary_path = proc_dir / "preprocessing_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    res = run_preprocessing(root)
    print(f"[Preprocessing] Aligned {res['total_aligned_months']} months -> {res['master_file']}")

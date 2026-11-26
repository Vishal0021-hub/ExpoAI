"""Optional FRED macroeconomic indicator ingestion module.

Uses the official FRED API when FRED_API_KEY is configured in the environment
or .env file. When FRED_API_KEY is absent, skips gracefully and records status
in data/external_metadata/fred_indicators.json so the rest of the pipeline runs.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import requests
from dotenv import load_dotenv

FRED_API_DOCS_URL = "https://fred.stlouisfed.org/docs/api/fred/"
FRED_SERIES_BASE_URL = "https://api.stlouisfed.org/fred/series"
FRED_OBS_BASE_URL = "https://api.stlouisfed.org/fred/series/observations"

TARGET_FRED_SERIES = {
    "brent_crude_fred": "DCOILBRENTEU",
    "usd_inr_fred": "DEXINUS",
}


def run_fred_ingestion(project_root: Path, timeout: int = 20) -> dict[str, Any]:
    """Fetch FRED series if FRED_API_KEY is set; otherwise skip gracefully."""
    load_dotenv(project_root / ".env")
    api_key = os.getenv("FRED_API_KEY", "").strip()

    raw_dir = project_root / "data" / "raw"
    meta_dir = project_root / "data" / "external_metadata"
    meta_dir.mkdir(parents=True, exist_ok=True)
    meta_path = meta_dir / "fred_indicators.json"

    if not api_key:
        metadata = {
            "source_name": "Federal Reserve Economic Data (FRED)",
            "source_url": FRED_API_DOCS_URL,
            "retrieval_date_utc": datetime.now(timezone.utc).isoformat(),
            "status": "skipped_missing_api_key",
            "message": (
                "FRED_API_KEY is not configured in .env. Skipping FRED API ingestion; "
                "World Bank Pink Sheet already provides monthly Brent crude oil."
            ),
            "target_series": TARGET_FRED_SERIES,
        }
        meta_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        return metadata

    raw_dir.mkdir(parents=True, exist_ok=True)
    series_results: dict[str, Any] = {}

    for key, series_id in TARGET_FRED_SERIES.items():
        meta_resp = requests.get(
            FRED_SERIES_BASE_URL,
            params={"series_id": series_id, "api_key": api_key, "file_type": "json"},
            timeout=timeout,
        )
        meta_resp.raise_for_status()
        series_info = meta_resp.json()["seriess"][0]

        obs_resp = requests.get(
            FRED_OBS_BASE_URL,
            params={"series_id": series_id, "api_key": api_key, "file_type": "json"},
            timeout=timeout,
        )
        obs_resp.raise_for_status()
        observations = obs_resp.json()["observations"]

        df = pd.DataFrame(observations)[["date", "value"]]
        df["value"] = pd.to_numeric(df["value"], errors="coerce")
        out_csv = raw_dir / f"fred_{series_id.lower()}.csv"
        df.to_csv(out_csv, index=False)

        series_results[key] = {
            "series_id": series_id,
            "title": series_info.get("title"),
            "frequency": series_info.get("frequency"),
            "units": series_info.get("units"),
            "observation_start": series_info.get("observation_start"),
            "observation_end": series_info.get("observation_end"),
            "missing_count": int(df["value"].isna().sum()),
            "raw_file": str(out_csv.as_posix()),
        }

    metadata = {
        "source_name": "Federal Reserve Economic Data (FRED)",
        "source_url": FRED_API_DOCS_URL,
        "retrieval_date_utc": datetime.now(timezone.utc).isoformat(),
        "status": "ingested",
        "series": series_results,
        "licensing_and_usage": "FRED API Terms of Use; verify individual series copyright notices.",
    }
    meta_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata

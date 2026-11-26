"""Configurable freight benchmark ingestion module.

Default benchmark:
    Freight Index Proxy (US Deep Sea Freight PPI) — FRED series PCU483111483111
    downloaded from FRED's public CSV endpoint (no API key required).

Designed with a configuration object so a licensed BDI CSV (Option C) can be
plugged in later via source_type='local_bdi_csv' without rewriting the pipeline.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import requests

FRED_PUBLIC_CSV_TEMPLATE = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"


@dataclass(frozen=True)
class FreightBenchmarkConfig:
    """Configuration for the freight benchmark data source."""

    source_type: str = "fred_public_csv"  # "fred_public_csv" | "local_bdi_csv"
    series_id: str = "PCU483111483111"
    label: str = "Freight Index Proxy (US Deep Sea Freight PPI)"
    unit: str = "Index (Jun 1988 = 100)"
    frequency: str = "monthly"
    raw_filename: str = "freight_proxy_pcu483111483111.csv"
    local_csv_path: str | None = None
    license_note: str = (
        "Public Domain (U.S. Bureau of Labor Statistics via FRED). "
        "This is a macro ocean-freight PPI proxy in index points, NOT the Baltic Dry Index "
        "and NOT a route-specific USD/tonne shipping rate."
    )

    @classmethod
    def from_env(cls) -> "FreightBenchmarkConfig":
        """Load optional overrides from environment variables."""
        source_type = os.getenv("FREIGHT_SOURCE_TYPE", "fred_public_csv").strip()
        series_id = os.getenv("FREIGHT_SERIES_ID", "PCU483111483111").strip()
        label = os.getenv(
            "FREIGHT_LABEL",
            "Freight Index Proxy (US Deep Sea Freight PPI)",
        ).strip()
        local_csv_path = os.getenv("FREIGHT_LOCAL_CSV_PATH", "").strip() or None
        raw_filename = (
            f"freight_proxy_{series_id.lower()}.csv"
            if source_type == "fred_public_csv"
            else "freight_bdi_licensed.csv"
        )
        return cls(
            source_type=source_type,
            series_id=series_id,
            label=label,
            raw_filename=raw_filename,
            local_csv_path=local_csv_path,
        )


def download_fred_public_csv(
    series_id: str,
    dest_path: Path,
    force: bool = False,
    timeout: int = 30,
) -> str:
    """Download a FRED public CSV untouched into dest_path and return source URL."""
    url = FRED_PUBLIC_CSV_TEMPLATE.format(series_id=series_id)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    if dest_path.exists() and not force:
        return url

    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    dest_path.write_bytes(resp.content)
    return url


def validate_freight_csv(csv_path: Path, value_col: str) -> dict[str, Any]:
    """Validate raw freight CSV structure without modifying the original file."""
    df = pd.read_csv(csv_path)
    date_col = "observation_date" if "observation_date" in df.columns else "date"
    if date_col not in df.columns:
        raise ValueError(f"Expected 'observation_date' or 'date' column in {csv_path}")
    if value_col not in df.columns:
        raise ValueError(f"Expected value column '{value_col}' in {csv_path}")

    parsed_dates = pd.to_datetime(df[date_col], errors="coerce")
    if parsed_dates.isna().any():
        raise ValueError(f"Invalid dates found in {csv_path}")

    numeric_vals = pd.to_numeric(df[value_col], errors="coerce")
    non_null_mask = numeric_vals.notna()
    valid_dates = parsed_dates[non_null_mask]

    return {
        "total_rows": int(len(df)),
        "non_null_count": int(non_null_mask.sum()),
        "missing_count": int((~non_null_mask).sum()),
        "start_date": str(parsed_dates.min().date()) if not df.empty else None,
        "end_date": str(parsed_dates.max().date()) if not df.empty else None,
        "first_valid_date": str(valid_dates.min().date()) if not valid_dates.empty else None,
        "last_valid_date": str(valid_dates.max().date()) if not valid_dates.empty else None,
    }


def run_freight_ingestion(
    project_root: Path,
    config: FreightBenchmarkConfig | None = None,
    force_download: bool = False,
) -> dict[str, Any]:
    """Ingest configured freight benchmark into data/raw/ and write metadata."""
    cfg = config or FreightBenchmarkConfig.from_env()
    raw_dir = project_root / "data" / "raw"
    meta_dir = project_root / "data" / "external_metadata"
    raw_dir.mkdir(parents=True, exist_ok=True)
    meta_dir.mkdir(parents=True, exist_ok=True)

    raw_path = raw_dir / cfg.raw_filename
    if cfg.source_type == "fred_public_csv":
        source_url = download_fred_public_csv(
            series_id=cfg.series_id,
            dest_path=raw_path,
            force=force_download,
        )
        value_col = cfg.series_id
    elif cfg.source_type == "local_bdi_csv":
        if not cfg.local_csv_path:
            raise ValueError("local_csv_path must be set when source_type='local_bdi_csv'.")
        src = Path(cfg.local_csv_path)
        if not src.exists():
            raise FileNotFoundError(f"Configured local freight CSV not found: {src}")
        if src.resolve() != raw_path.resolve():
            raw_path.write_bytes(src.read_bytes())
        source_url = f"local_file://{src.as_posix()}"
        value_col = cfg.series_id
    else:
        raise ValueError(f"Unsupported freight source_type: {cfg.source_type}")

    stats = validate_freight_csv(raw_path, value_col=value_col)

    metadata = {
        "benchmark_label": cfg.label,
        "source_type": cfg.source_type,
        "series_id": cfg.series_id,
        "source_name": (
            "Federal Reserve Economic Data (FRED) — U.S. Bureau of Labor Statistics"
            if cfg.source_type == "fred_public_csv"
            else "User-Supplied Licensed Freight CSV"
        ),
        "source_url": source_url,
        "retrieval_date_utc": datetime.now(timezone.utc).isoformat(),
        "raw_file": str(raw_path.as_posix()),
        "frequency": cfg.frequency,
        "unit": cfg.unit,
        "date_coverage": {
            "start": stats["start_date"],
            "end": stats["end_date"],
            "observations": stats["total_rows"],
        },
        "missing_values": {
            "non_null_count": stats["non_null_count"],
            "missing_count": stats["missing_count"],
            "first_valid_date": stats["first_valid_date"],
            "last_valid_date": stats["last_valid_date"],
        },
        "licensing_and_usage": cfg.license_note,
    }

    meta_path = meta_dir / "freight_benchmark.json"
    meta_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata

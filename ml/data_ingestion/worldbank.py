"""World Bank Commodity Markets (Pink Sheet) ingestion module.

Downloads and preserves the original CMO-Historical-Data-Monthly.xlsx untouched
in data/raw/, dynamically reads series names and units from workbook headers,
extracts target commodity series, and writes complete provenance metadata.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import openpyxl
import pandas as pd
import requests

PINK_SHEET_LANDING_URL = "https://www.worldbank.org/en/research/commodity-markets"
DEFAULT_MONTHLY_XLSX_URL = (
    "https://thedocs.worldbank.org/en/doc/"
    "74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Historical-Data-Monthly.xlsx"
)

TARGET_SERIES = {
    "coal_australia": "Coal, Australian",
    "coal_south_africa": "Coal, South African **",
    "iron_ore": "Iron ore, cfr spot",
    "crude_oil_brent": "Crude oil, Brent",
}


def discover_monthly_xlsx_url(timeout: int = 20) -> str:
    """Discover the latest CMO-Historical-Data-Monthly.xlsx URL from World Bank."""
    try:
        resp = requests.get(PINK_SHEET_LANDING_URL, timeout=timeout)
        resp.raise_for_status()
        matches = re.findall(
            r"https?://[a-zA-Z0-9./_-]*CMO-Historical-Data-Monthly\.xlsx",
            resp.text,
            flags=re.IGNORECASE,
        )
        if matches:
            return matches[0]
    except requests.RequestException:
        pass
    return DEFAULT_MONTHLY_XLSX_URL


def download_pink_sheet(
    raw_dir: Path,
    url: str | None = None,
    force: bool = False,
    timeout: int = 60,
) -> tuple[Path, str]:
    """Download CMO-Historical-Data-Monthly.xlsx into raw_dir without modifying it."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    target_path = raw_dir / "CMO-Historical-Data-Monthly.xlsx"
    resolved_url = url or discover_monthly_xlsx_url()

    if target_path.exists() and not force:
        return target_path, resolved_url

    resp = requests.get(resolved_url, timeout=timeout)
    resp.raise_for_status()
    target_path.write_bytes(resp.content)
    return target_path, resolved_url


def _find_header_rows(ws: Any) -> tuple[int, int, int]:
    """Locate (series_name_row, unit_row, data_start_row) dynamically."""
    series_row_idx: int | None = None
    for idx, row in enumerate(ws.iter_rows(min_row=1, max_row=20, values_only=True), start=1):
        row_text = [str(cell).strip() if cell is not None else "" for cell in row]
        if any("Coal, Australian" in cell for cell in row_text):
            series_row_idx = idx
            break

    if series_row_idx is None:
        raise ValueError("Could not locate series header row containing 'Coal, Australian'.")

    unit_row_idx = series_row_idx + 1
    data_start_idx = series_row_idx + 2
    return series_row_idx, unit_row_idx, data_start_idx


def _parse_wb_month(value: Any) -> str | None:
    """Parse World Bank 'YYYYMmm' period strings into 'YYYY-MM-01' ISO dates."""
    if value is None:
        return None
    text = str(value).strip()
    match = re.match(r"^(\d{4})M(\d{2})$", text)
    if not match:
        return None
    year, month = match.groups()
    return f"{year}-{month}-01"


def extract_pink_sheet_series(
    xlsx_path: Path,
    extracted_csv_path: Path,
    metadata_path: Path,
    source_url: str = DEFAULT_MONTHLY_XLSX_URL,
) -> dict[str, Any]:
    """Extract target series from the Pink Sheet workbook and save metadata."""
    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    if "Monthly Prices" not in wb.sheetnames:
        raise ValueError(f"Expected 'Monthly Prices' sheet, found {wb.sheetnames}")

    ws = wb["Monthly Prices"]
    series_row_idx, unit_row_idx, data_start_idx = _find_header_rows(ws)

    header_rows = list(
        ws.iter_rows(min_row=series_row_idx, max_row=unit_row_idx, values_only=True)
    )
    raw_names = [str(c).strip() if c is not None else "" for c in header_rows[0]]
    raw_units = [str(c).strip() if c is not None else "" for c in header_rows[1]]

    col_mapping: dict[str, dict[str, Any]] = {}
    for canonical_key, expected_name in TARGET_SERIES.items():
        if expected_name not in raw_names:
            raise ValueError(f"Series '{expected_name}' not found in workbook headers.")
        col_idx = raw_names.index(expected_name)
        col_mapping[canonical_key] = {
            "col_idx": col_idx,
            "series_name": expected_name,
            "unit": raw_units[col_idx].strip("()"),
        }

    records: list[dict[str, Any]] = []
    for row in ws.iter_rows(min_row=data_start_idx, values_only=True):
        iso_date = _parse_wb_month(row[0] if row else None)
        if iso_date is None:
            continue
        record: dict[str, Any] = {"date": iso_date, "period": str(row[0]).strip()}
        for canonical_key, info in col_mapping.items():
            raw_val = row[info["col_idx"]] if info["col_idx"] < len(row) else None
            if raw_val is None or str(raw_val).strip() in {"", "…", "...", "NA", "n.a."}:
                record[canonical_key] = None
            else:
                record[canonical_key] = float(raw_val)
        records.append(record)

    df = pd.DataFrame(records)
    extracted_csv_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(extracted_csv_path, index=False)

    series_meta: dict[str, Any] = {}
    for canonical_key, info in col_mapping.items():
        non_null = df.dropna(subset=[canonical_key])
        series_meta[canonical_key] = {
            "workbook_series_name": info["series_name"],
            "unit": info["unit"],
            "total_rows": int(len(df)),
            "non_null_count": int(len(non_null)),
            "missing_count": int(df[canonical_key].isna().sum()),
            "first_valid_date": str(non_null["date"].iloc[0]) if not non_null.empty else None,
            "last_valid_date": str(non_null["date"].iloc[-1]) if not non_null.empty else None,
        }

    metadata = {
        "source_name": "World Bank Commodity Price Data (The Pink Sheet)",
        "landing_url": PINK_SHEET_LANDING_URL,
        "source_url": source_url,
        "retrieval_date_utc": datetime.now(timezone.utc).isoformat(),
        "raw_file": str(xlsx_path.as_posix()),
        "extracted_file": str(extracted_csv_path.as_posix()),
        "sheet_name": "Monthly Prices",
        "frequency": "monthly",
        "date_coverage": {
            "start": str(df["date"].iloc[0]) if not df.empty else None,
            "end": str(df["date"].iloc[-1]) if not df.empty else None,
            "observations": int(len(df)),
        },
        "series": series_meta,
        "licensing_and_usage": (
            "World Bank Open Data (CC BY 4.0). Original workbook preserved untouched; "
            "missing historical values are retained as null without fabrication."
        ),
    }

    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata


def run_worldbank_ingestion(project_root: Path, force_download: bool = False) -> dict[str, Any]:
    """Run full World Bank Pink Sheet download and extraction."""
    raw_dir = project_root / "data" / "raw"
    meta_dir = project_root / "data" / "external_metadata"
    xlsx_path, url = download_pink_sheet(raw_dir=raw_dir, force=force_download)
    return extract_pink_sheet_series(
        xlsx_path=xlsx_path,
        extracted_csv_path=raw_dir / "worldbank_pink_sheet_extracted.csv",
        metadata_path=meta_dir / "worldbank_pink_sheet.json",
        source_url=url,
    )

"""Validation tests for Phase 1 data acquisition."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from ml.data_ingestion.fred import run_fred_ingestion
from ml.data_ingestion.freight import (
    FreightBenchmarkConfig,
    run_freight_ingestion,
    validate_freight_csv,
)
from ml.data_ingestion.ports import run_ports_ingestion
from ml.data_ingestion.worldbank import extract_pink_sheet_series

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_worldbank_raw_workbook_exists_and_extracts(tmp_path: Path) -> None:
    raw_xlsx = PROJECT_ROOT / "data" / "raw" / "CMO-Historical-Data-Monthly.xlsx"
    assert raw_xlsx.exists(), "Raw World Bank Pink Sheet workbook must exist in data/raw/."

    csv_out = tmp_path / "wb_extracted.csv"
    meta_out = tmp_path / "wb_meta.json"
    meta = extract_pink_sheet_series(raw_xlsx, csv_out, meta_out)

    df = pd.read_csv(csv_out)
    assert not df.empty
    for col in ["date", "coal_australia", "coal_south_africa", "iron_ore", "crude_oil_brent"]:
        assert col in df.columns

    assert meta["series"]["coal_australia"]["unit"] == "$/mt"
    assert meta["series"]["iron_ore"]["unit"] == "$/dmtu"
    assert meta["series"]["crude_oil_brent"]["unit"] == "$/bbl"
    # Verify missing values are preserved as NaN, not fabricated
    assert meta["series"]["coal_australia"]["missing_count"] > 0


def test_ports_ingestion_records_three_east_coast_ports(tmp_path: Path) -> None:
    (tmp_path / "data" / "raw").mkdir(parents=True)
    (tmp_path / "data" / "external_metadata").mkdir(parents=True)
    meta = run_ports_ingestion(tmp_path, verify_remote=False)

    assert meta["port_count"] == 3
    assert set(meta["ports_included"]) == {"Paradip", "Visakhapatnam", "Chennai"}
    ports_data = json.loads((tmp_path / "data" / "raw" / "indian_ports_east_coast.json").read_text())
    assert len(ports_data) == 3


def test_fred_skips_gracefully_without_api_key(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.delenv("FRED_API_KEY", raising=False)
    meta = run_fred_ingestion(tmp_path)
    assert meta["status"] == "skipped_missing_api_key"
    assert (tmp_path / "data" / "external_metadata" / "fred_indicators.json").exists()


def test_freight_proxy_raw_csv_exists_and_validates() -> None:
    raw_csv = PROJECT_ROOT / "data" / "raw" / "freight_proxy_pcu483111483111.csv"
    assert raw_csv.exists(), "Raw freight proxy CSV must exist in data/raw/."

    stats = validate_freight_csv(raw_csv, value_col="PCU483111483111")
    assert stats["total_rows"] > 400
    assert stats["non_null_count"] > 400

    meta_path = PROJECT_ROOT / "data" / "external_metadata" / "freight_benchmark.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    assert meta["benchmark_label"] == "Freight Index Proxy (US Deep Sea Freight PPI)"
    assert meta["series_id"] == "PCU483111483111"
    assert meta["frequency"] == "monthly"


def test_freight_config_supports_local_csv_override(tmp_path: Path) -> None:
    sample_csv = tmp_path / "custom_bdi.csv"
    sample_csv.write_text("observation_date,BDI\n2024-01-01,1500\n2024-02-01,1620\n", encoding="utf-8")

    cfg = FreightBenchmarkConfig(
        source_type="local_bdi_csv",
        series_id="BDI",
        label="Baltic Dry Index (Licensed)",
        unit="Index Points",
        frequency="monthly",
        raw_filename="freight_bdi_licensed.csv",
        local_csv_path=str(sample_csv),
    )
    meta = run_freight_ingestion(tmp_path, config=cfg)
    assert meta["source_type"] == "local_bdi_csv"
    assert meta["date_coverage"]["observations"] == 2
    assert (tmp_path / "data" / "raw" / "freight_bdi_licensed.csv").exists()

"""Reproducible CLI entrypoint for Phase 1 data acquisition."""

from __future__ import annotations

from pathlib import Path

from ml.data_ingestion.fred import run_fred_ingestion
from ml.data_ingestion.freight import run_freight_ingestion
from ml.data_ingestion.ports import run_ports_ingestion
from ml.data_ingestion.worldbank import run_worldbank_ingestion


def main() -> None:
    project_root = Path(__file__).resolve().parents[2]
    wb_meta = run_worldbank_ingestion(project_root)
    print(f"[World Bank] Extracted {wb_meta['date_coverage']['observations']} monthly rows.")

    freight_meta = run_freight_ingestion(project_root)
    print(
        f"[Freight] {freight_meta['benchmark_label']}: "
        f"{freight_meta['date_coverage']['observations']} {freight_meta['frequency']} rows."
    )

    ports_meta = run_ports_ingestion(project_root)
    print(f"[Indian Ports] Recorded {ports_meta['port_count']} ports: {ports_meta['ports_included']}")

    fred_meta = run_fred_ingestion(project_root)
    print(f"[FRED] Status: {fred_meta['status']}")


if __name__ == "__main__":
    main()

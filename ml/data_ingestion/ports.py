"""Indian East Coast port metadata ingestion module.

Records official port context for Paradip, Visakhapatnam, and Chennai from
Ministry of Ports, Shipping and Waterways (shipmin.gov.in). Does not invent
port charges or route-specific freight rates.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

SHIPMIN_URL = "https://shipmin.gov.in/"

EAST_COAST_PORTS: list[dict[str, Any]] = [
    {
        "port_code": "INPRT",
        "port_name": "Paradip Port Authority",
        "short_name": "Paradip",
        "state": "Odisha",
        "coast": "East Coast of India",
        "latitude": 20.2654,
        "longitude": 86.6766,
        "major_bulk_commodities": ["Thermal Coal", "Coking Coal", "Iron Ore"],
        "source_url": SHIPMIN_URL,
        "cargo_handling_context": (
            "Major East Coast deep-water bulk port handling imported coal and iron ore exports; "
            "port/handling charges are user-editable assumptions in procurement scenarios."
        ),
    },
    {
        "port_code": "INVTZ",
        "port_name": "Visakhapatnam Port Authority",
        "short_name": "Visakhapatnam",
        "state": "Andhra Pradesh",
        "coast": "East Coast of India",
        "latitude": 17.6868,
        "longitude": 83.2185,
        "major_bulk_commodities": ["Steam Coal", "Coking Coal", "Iron Ore"],
        "source_url": SHIPMIN_URL,
        "cargo_handling_context": (
            "Major East Coast multi-commodity port with mechanized bulk coal and iron ore terminals; "
            "port/handling charges are user-editable assumptions in procurement scenarios."
        ),
    },
    {
        "port_code": "INMAA",
        "port_name": "Chennai Port Authority",
        "short_name": "Chennai",
        "state": "Tamil Nadu",
        "coast": "East Coast of India",
        "latitude": 13.0844,
        "longitude": 80.2925,
        "major_bulk_commodities": ["Coal", "Iron Ore", "Dry Bulk"],
        "source_url": SHIPMIN_URL,
        "cargo_handling_context": (
            "Major East Coast gateway port; port/handling charges are user-editable assumptions "
            "in procurement scenarios."
        ),
    },
]


def check_shipmin_reachability(timeout: int = 15) -> dict[str, Any]:
    """Check HTTP reachability of shipmin.gov.in without scraping restricted data."""
    try:
        resp = requests.get(
            SHIPMIN_URL,
            timeout=timeout,
            headers={"User-Agent": "ExpoAI-DataIngestion/1.0"},
        )
        return {"reachable": resp.status_code == 200, "status_code": resp.status_code}
    except requests.RequestException as exc:
        return {"reachable": False, "status_code": None, "error": str(exc)}


def run_ports_ingestion(project_root: Path, verify_remote: bool = True) -> dict[str, Any]:
    """Write structured East Coast Indian port reference data and metadata."""
    raw_dir = project_root / "data" / "raw"
    meta_dir = project_root / "data" / "external_metadata"
    raw_dir.mkdir(parents=True, exist_ok=True)
    meta_dir.mkdir(parents=True, exist_ok=True)

    reachability = check_shipmin_reachability() if verify_remote else {"reachable": None}

    ports_path = raw_dir / "indian_ports_east_coast.json"
    ports_path.write_text(json.dumps(EAST_COAST_PORTS, indent=2), encoding="utf-8")

    metadata = {
        "source_name": "Ministry of Ports, Shipping and Waterways (MoPSW), Government of India",
        "source_url": SHIPMIN_URL,
        "retrieval_date_utc": datetime.now(timezone.utc).isoformat(),
        "remote_check": reachability,
        "raw_file": str(ports_path.as_posix()),
        "port_count": len(EAST_COAST_PORTS),
        "ports_included": [p["short_name"] for p in EAST_COAST_PORTS],
        "frequency": "reference / static port registry",
        "units": "coordinates (decimal degrees); no tariff or freight rates assumed",
        "missing_values": "none in registry fields",
        "licensing_and_usage": (
            "Official Government of India port directory context. Port charges are not "
            "invented and must be supplied as user-editable assumptions in Phase 8."
        ),
    }

    meta_path = meta_dir / "indian_ports.json"
    meta_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata

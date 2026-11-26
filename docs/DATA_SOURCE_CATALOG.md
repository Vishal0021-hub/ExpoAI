# Data Source Catalog

Every ingested dataset records Source Name, Source URL, Retrieval Date, Date Coverage, Frequency, Units, Missing-Value Information, and Licensing/Usage Notes.

## 1. World Bank Commodity Markets (The Pink Sheet) — **Ingested**
- **Source Name:** World Bank Commodity Price Data (The Pink Sheet)
- **Landing URL:** https://www.worldbank.org/en/research/commodity-markets
- **Direct File URL:** https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Historical-Data-Monthly.xlsx
- **Retrieval Date:** 2026-11-26 (UTC)
- **Frequency:** Monthly (`1960-01-01` to `2026-10-01`, 802 rows)
- **Raw File (untouched):** `data/raw/CMO-Historical-Data-Monthly.xlsx`
- **Metadata File:** `data/external_metadata/worldbank_pink_sheet.json`
- **Licensing:** World Bank Open Data (CC BY 4.0)

| Canonical Key | Workbook Series Name | Unit | Coverage | Non-Null | Missing |
|---|---|---|---|---|---|
| `coal_australia` | `Coal, Australian` | `$/mt` | `1970-01-01` – `2026-10-01` | 682 | 120 (pre-1970) |
| `coal_south_africa` | `Coal, South African **` | `$/mt` | `1984-01-01` – `2026-10-01` | 514 | 288 (pre-1984) |
| `iron_ore` | `Iron ore, cfr spot` | `$/dmtu` | `1960-01-01` – `2026-10-01` | 802 | 0 |
| `crude_oil_brent` | `Crude oil, Brent` | `$/bbl` | `1960-01-01` – `2026-10-01` | 802 | 0 |

## 2. Indian East Coast Ports — **Ingested**
- **Source Name:** Ministry of Ports, Shipping and Waterways (MoPSW), Government of India
- **Source URL:** https://shipmin.gov.in/
- **Retrieval Date:** 2026-11-26 (UTC) — verified HTTP 200 reachable
- **Scope:** Paradip (`INPRT`), Visakhapatnam (`INVTZ`), Chennai (`INMAA`)
- **Raw File:** `data/raw/indian_ports_east_coast.json`
- **Metadata File:** `data/external_metadata/indian_ports.json`
- **Notes:** Reference port registry only; no invented tariffs or route-specific freight rates.

## 3. Macroeconomic Indicators (FRED) — **Optional / Skipped (Missing API Key)**
- **Source Name:** Federal Reserve Economic Data (FRED)
- **API Docs:** https://fred.stlouisfed.org/docs/api/fred/
- **Target Series:** `DCOILBRENTEU` (Brent Crude), `DEXINUS` (USD/INR)
- **Status:** `skipped_missing_api_key` — `ml/data_ingestion/fred.py` runs gracefully without `FRED_API_KEY` and will ingest automatically once `FRED_API_KEY` is added to `.env`.
- **Metadata File:** `data/external_metadata/fred_indicators.json`

## 4. Freight Benchmark — **Ingested (Proxy)**
- **Display Label:** `Freight Index Proxy (US Deep Sea Freight PPI)`
- **Source Name:** Federal Reserve Economic Data (FRED) — U.S. Bureau of Labor Statistics
- **Series ID:** `PCU483111483111` (configurable via `FreightBenchmarkConfig` / env vars; supports swapping in a licensed BDI CSV via `source_type="local_bdi_csv"`)
- **Source URL:** https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCU483111483111
- **Retrieval Date:** 2026-11-26 (UTC)
- **Date Coverage:** `1988-06-01` – `2026-10-01` (461 monthly observations, 0 missing)
- **Frequency:** Monthly
- **Units:** `Index (Jun 1988 = 100)`
- **Raw File (untouched):** `data/raw/freight_proxy_pcu483111483111.csv`
- **Metadata File:** `data/external_metadata/freight_benchmark.json`
- **Licensing & Usage:** Public Domain (U.S. Bureau of Labor Statistics via FRED). Strictly labelled as a macro ocean-freight PPI proxy in index points—**never** as BDI or as a route-specific USD/tonne shipping rate.

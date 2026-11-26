# Technical Decisions Log

All architectural, tooling, and data decisions are recorded here chronologically.

## DEC-001: Python 3.12 with Local Virtual Environment (`venv`)
- **Date:** 2026-11-26
- **Decision:** Standardize on **Python 3.12** for all backend and ML development, running locally inside a project `.venv` during Phases 1–9 and pinned to `python:3.12` in Docker for Phase 10 deployment.
- **Rationale:** Matches the finalized technology stack (Python 3.11 or 3.12), avoids disrupting the host's global Python 3.13 installation, and provides better wheel/build compatibility for `prophet` (`cmdstanpy`) and `statsmodels`.

## DEC-002: Graceful Optionality for FRED API Key
- **Date:** 2026-11-26
- **Decision:** Build the Phase 1 ingestion and downstream pipelines to operate cleanly without `FRED_API_KEY` present in `.env`, prioritizing World Bank commodity data and Indian port metadata first, and enabling FRED macro series ingestion as soon as `FRED_API_KEY` is configured.
- **Rationale:** Satisfies Engineering Rule #17 (keep the application usable when optional external data sources are unavailable) and unblocks Phase 1 progress.

## DEC-003: Strict Freight Benchmark Licensing & Unit Policy
- **Date:** 2026-11-26
- **Decision:** Verify Baltic Dry Index (BDI) public availability and licensing before building any freight ingestion code; if restricted, stop and present legal open/academic proxy candidates to the user for approval. Never convert index points silently into USD/tonne.
- **Rationale:** Prevents licensing violations and ensures procurement cost math in Phase 8 remains transparent and accurate.

## DEC-004: Freight Benchmark Proxy Selection (`PCU483111483111`)
- **Date:** 2026-11-26
- **Decision:** Because official Baltic Exchange BDI historical data is subscription-gated, adopt **FRED `PCU483111483111`** (U.S. BLS Producer Price Index: Deep Sea Freight Transportation, monthly, public domain) as the MVP freight benchmark proxy, labelled everywhere as `"Freight Index Proxy (US Deep Sea Freight PPI)"`.
- **Configurability:** Implemented `FreightBenchmarkConfig` in `ml/data_ingestion/freight.py` supporting `source_type="fred_public_csv"` and `source_type="local_bdi_csv"` so a licensed BDI CSV can be plugged in later without rewriting the pipeline.

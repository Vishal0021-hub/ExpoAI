# Project Requirements

## 1. Purpose
Build an intelligent, data-driven freight forecasting and procurement decision-support platform for organizations importing bulk commodities (starting with Coal, extending to Iron Ore) from overseas to the East Coast of India (Paradip, Visakhapatnam, Chennai).

## 2. MVP Functional Scope
1. **Historical Data Ingestion & Storage**: Real, traceable public datasets for bulk commodities (World Bank Pink Sheet), freight benchmark (BDI or approved open proxy), macroeconomic indicators (FRED when API key is available), and Indian port metadata (`shipmin.gov.in`).
2. **Monthly Granularity**: Forecast at monthly frequency. Daily/weekly series must be resampled to monthly with a documented aggregation rule while preserving raw files untouched.
3. **Independent Forecasting Pipelines**:
   - Freight benchmark forecasting (1, 3, and 6 months ahead with prediction intervals).
   - Coal price forecasting (1, 3, and 6 months ahead with prediction intervals).
   - Models: Naive baseline, ARIMA, SARIMA, Prophet, and optional XGBoost.
4. **Model Evaluation**: Walk-forward (rolling-origin) validation using MAE, RMSE, and MAPE (where non-zero), always benchmarked against the Naive baseline.
5. **REST API (FastAPI)**: Expose historical data, forecasts, model metrics, port metadata, and procurement cost calculations with OpenAPI docs, validation, and service-layer separation.
6. **PostgreSQL Persistence**: Normalized schema via SQLAlchemy 2.x and Alembic migrations.
7. **Interactive Dashboard (React + TypeScript + Vite + Tailwind + Recharts)**: 7 pages (Overview, Freight Market Analysis, Commodity Market Analysis, Forecasting Centre, Procurement Planner, Model Performance, Reports) with loading, error, and empty states.
8. **Procurement Decision-Support Engine**: Deterministic landed-cost calculator comparing procurement now vs. 1 month vs. 3 months, with low/central/high uncertainty bands and explainable cost drivers.

## 3. Non-Functional & Engineering Constraints
- **No fabricated historical data**; synthetic data permitted only in automated tests or clearly labelled UI demos.
- **No silent unit conversion**: Freight indices (index points) must never be silently converted to USD/tonne. Per-tonne freight rates in procurement calculations must be user-provided or explicitly labelled user-editable assumptions.
- **Graceful degradation**: System must remain usable when optional external sources (e.g., FRED without `FRED_API_KEY`) are unavailable.
- **No forecasting logic inside API route handlers**.
- **Pinned dependencies** in `backend/requirements.txt` and `frontend/package.json` after verifying `prophet` + `statsmodels` compatibility on Python 3.12.

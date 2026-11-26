# Development Roadmap

Every phase concludes with a **Phase Completion Report** and a mandatory **phase gate** (stop and wait for user approval before proceeding).

| Phase | Name | Key Deliverables | Depends On |
|---|---|---|---|
| 0 | Project Initialization & Planning | Git init, `.gitignore`, `.env.example`, Section 8 folder skeleton, planning docs in `docs/` | — |
| 1 | Data Acquisition | `ml/data_ingestion/`, raw datasets in `data/raw/`, metadata in `data/external_metadata/`, `DATA_SOURCE_CATALOG.md`, ingestion tests | Phase 0 |
| 2 | Data Preprocessing & EDA | `ml/preprocessing/`, `ml/eda/`, `ml/feature_engineering/`, `data/processed/`, leakage-safe features & plots | Phase 1 |
| 3 | Forecasting Model Development | Independent Freight & Commodity pipelines (`ml/forecasting/`), Naive/ARIMA/SARIMA/Prophet/(XGBoost), 1/3/6m forecasts, `ml/artifacts/` | Phase 2 |
| 4 | Model Evaluation | Walk-forward validation (`ml/evaluation/`), MAE/RMSE/MAPE vs. Naive, `docs/MODEL_EVALUATION.md` | Phase 3 |
| 5 | Backend Development | FastAPI endpoints, Pydantic schemas, service layer, CORS, unit tests | Phases 3–4 |
| 6 | PostgreSQL Integration | SQLAlchemy 2.x normalized models, Alembic migrations, seed scripts, Dockerized Postgres | Phase 5 |
| 7 | Frontend Dashboard | 7 React pages, Recharts charts, loading/error/empty states, API integration | Phases 5–6 |
| 8 | Procurement Decision-Support Engine | Deterministic landed-cost service, 0/1/3m scenarios, uncertainty sensitivity, explainable drivers | Phases 5–7 |
| 9 | Integration & QA | End-to-end tests (UI ↔ API ↔ DB ↔ ML), leakage checks, edge-case validation | Phases 7–8 |
| 10 | Deployment & Documentation | Dockerfiles, `docker-compose.yml`, GitHub Actions CI, final docs & presentation material | Phase 9 |

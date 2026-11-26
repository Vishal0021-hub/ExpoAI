# ExpoAI — Intelligent Freight Forecasting & Bulk Cargo Procurement Platform

Data-driven freight forecasting and procurement decision-support platform for bulk commodity imports (starting with Coal, extending to Iron Ore) from overseas to the East Coast of India (Paradip, Visakhapatnam, Chennai).

## Architecture Overview

- **ML Pipeline (`ml/`)**: Data ingestion, validation, EDA, leakage-safe feature engineering, independent Freight & Commodity time-series forecasting (Naive, ARIMA, SARIMA, Prophet, optional XGBoost), and walk-forward evaluation.
- **Backend (`backend/`)**: Python 3.12 + FastAPI + SQLAlchemy 2.x + Alembic + PostgreSQL.
- **Frontend (`frontend/`)**: React + TypeScript + Vite + Tailwind CSS + Recharts + Axios + React Router.
- **Docs (`docs/`)**: Requirements, system architecture, roadmap, data source catalog, implementation status, technical decisions, and model evaluation reports.

## Current Status

- **Phase 0**: Project initialization, folder structure, and planning documentation.
- See [docs/IMPLEMENTATION_STATUS.md](docs/IMPLEMENTATION_STATUS.md) for live progress.

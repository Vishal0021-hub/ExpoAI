# System Architecture

## 1. High-Level Data & Service Flow

```text
DATA SOURCES (World Bank Pink Sheet, Freight Benchmark, FRED, shipmin.gov.in)
    |
    v
DATA INGESTION (ml/data_ingestion/) -> data/raw/ + data/external_metadata/
    |
    v
DATA VALIDATION & CLEANING (ml/preprocessing/) -> data/processed/
    |
    v
EXPLORATORY DATA ANALYSIS (ml/eda/)
    |
    v
FEATURE ENGINEERING (ml/feature_engineering/) [leakage-safe lags, rolling means, pct changes, calendar]
    |
    +-------------------------------+
    |                               |
    v                               v
FREIGHT FORECASTING             COMMODITY FORECASTING
(ml/forecasting/freight/)       (ml/forecasting/commodity/)
    |                               |
    +---------------+---------------+
                    |
                    v
            MODEL EVALUATION (ml/evaluation/) -> ml/artifacts/ + docs/MODEL_EVALUATION.md
                    |
                    v
            FORECAST SERVICES (backend/app/services/)
                    |
                    v
            FASTAPI REST API (backend/app/api/) <-> POSTGRESQL (backend/app/models/, alembic/)
                    |
                    v
            REACT DASHBOARD (frontend/src/)
                    |
                    v
            PROCUREMENT DECISION ENGINE (backend/app/services/ + frontend Procurement Planner)
```

## 2. Finalized Technology Stack
- **Frontend**: React.js (Vite), TypeScript, Tailwind CSS, Recharts, Axios, React Router, Vitest + React Testing Library.
- **Backend**: Python 3.12, FastAPI, Pydantic + `pydantic-settings`, SQLAlchemy 2.x, Alembic, Uvicorn, Pytest.
- **Data & ML**: Pandas, NumPy, OpenPyXL, Requests, Statsmodels, Scikit-learn, Prophet, Joblib, optional XGBoost.
- **Database**: PostgreSQL.
- **DevOps**: Docker, Docker Compose, GitHub Actions.

## 3. Architectural Boundaries
- `ml/` owns offline data ingestion, preprocessing, EDA, feature engineering, model training, and walk-forward evaluation.
- `backend/` owns REST API routing, request/response schemas, database persistence, deterministic procurement calculations, and loading trained model artifacts via `services/`.
- `frontend/` owns UI state, API consumption via `services/`, and Recharts visualizations.

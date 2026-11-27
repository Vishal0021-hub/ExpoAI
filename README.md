# ExpoAI — Intelligent Freight Forecasting & Bulk Cargo Procurement Platform

[![CI Pipeline](https://github.com/mishr/ExpoAI/actions/workflows/ci.yml/badge.svg)](https://github.com/mishr/ExpoAI/actions)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/release/python-3120/)
[![Node 22](https://img.shields.io/badge/node-22.x-green.svg)](https://nodejs.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An intelligent, data-driven freight forecasting and procurement decision-support platform engineered for overseas bulk commodity imports (Australian & South African Coal, Iron Ore) arriving at major East Coast ports of India (**Paradip `INPRT`**, **Visakhapatnam `INVTZ`**, **Chennai `INMAA`**).

---

## Table of Contents
- [Executive Overview](#executive-overview)
- [System Architecture](#system-architecture)
- [Real Historical Data Lineage](#real-historical-data-lineage)
- [AI Forecasting Models & Tournament Results](#ai-forecasting-models--tournament-results)
- [Deterministic Procurement Engine](#deterministic-procurement-engine)
- [User Interface & Pinterest-Style Dashboard](#user-interface--pinterest-style-dashboard)
- [Database & Authentication](#database--authentication)
- [Quick Start Guide](#quick-start-guide)
  - [Option A: One-Command Local Runner (Recommended)](#option-a-one-command-local-runner-recommended)
  - [Option B: Production Docker Compose](#option-b-production-docker-compose)
  - [Option C: Manual Development Setup](#option-c-manual-development-setup)
- [Automated Testing Suite](#automated-testing-suite)
- [API Endpoints Reference](#api-endpoints-reference)
- [Repository Structure](#repository-structure)
- [Governance & Disclaimers](#governance--disclaimers)

---

## Executive Overview
Importing dry bulk commodities to India's East Coast demands high-precision vessel chartering decisions across volatile ocean freight regimes and fluctuating spot commodity prices. ExpoAI replaces static spreadsheet heuristics with:
1. **Auditable Time-Series ML Models** (Naive, ARIMA, SARIMA, Prophet) strictly backtested using rolling-origin walk-forward validation (13 temporal origins) with zero future data leakage.
2. **Transparent Landed-Cost Procurement Optimization** calculating total delivered cost across 0-month (spot), 1-month, and 3-month forward windows with 95% uncertainty envelopes and freight sensitivity analysis.
3. **Database-Backed Authentication** with role-based access for Lead Chartering Analysts and Bulk Procurement Executives.
4. **Pinterest-Style Maritime Operations Dashboard** providing vessel tracking for Capesize, Panamax, and Supramax voyages alongside high-contrast financial telemetry.

---

## System Architecture

```mermaid
flowchart TD
    subgraph Data Layer
        WB["World Bank Pink Sheet (1960–2026)<br/>Coal, Iron Ore, Brent"]
        FRED["FRED Public St. Louis (1988–2026)<br/>PCU483111483111 Deep Sea PPI"]
        PORTS["Ministry of Ports (shipmin.gov.in)<br/>Paradip, Vizag, Chennai"]
    end

    subgraph ML Pipeline
        PIPE["Causal Preprocessor & Features<br/>ml/preprocessing/pipeline.py"]
        MODELS["Model Tournament (Cutoff: 2025-10-01)<br/>Naive | ARIMA | SARIMA | Prophet"]
        EVAL["13-Fold Rolling Walk-Forward Validation<br/>docs/MODEL_EVALUATION.md"]
        ART["Serialized Model Artifacts (.joblib)<br/>ml/artifacts/"]
    end

    subgraph Backend Services
        FASTAPI["FastAPI 0.165 REST API (Python 3.12)"]
        AUTH["JWT & Bcrypt Authentication Service"]
        PROC["Deterministic Procurement Engine<br/>backend/app/services/procurement_service.py"]
        DB[(PostgreSQL 16 / SQLite<br/>SQLAlchemy 2.x ORM)]
    end

    subgraph Frontend Client
        REACT["React 18 + Vite 6 + TypeScript<br/>Tailwind CSS + Recharts"]
        NAV["Top Maritime Header & Profile Dropdown"]
        DECK["Pinterest-Style Model & Fleet Masonry Deck"]
    end

    WB --> PIPE
    FRED --> PIPE
    PORTS --> DB
    PIPE --> MODELS --> EVAL --> ART
    ART --> FASTAPI
    DB <--> FASTAPI
    FASTAPI <--> PROC
    FASTAPI <--> AUTH
    FASTAPI <--> REACT
    REACT --> NAV
    REACT --> DECK
```

---

## Real Historical Data Lineage

All forecasts and charts originate from real public data ingested and saved untouched in `data/raw/`:

| Dataset | Series Code / Source | Time Coverage | Frequency | Metric / Unit | Description |
|---|---|---|---|---|---|
| **Australian Coal** | `COAL_AUSTRALIAN` (World Bank) | 1960-01 to 2026-10 (802 cycles) | Monthly | Nominal USD/metric ton | FOB Newcastle / Port Kembla (6,000 kcal/kg) |
| **South African Coal** | `COAL_SOUTH_AFRICA` (World Bank) | 1960-01 to 2026-10 (802 cycles) | Monthly | Nominal USD/metric ton | FOB Richards Bay (6,000 kcal/kg) |
| **Iron Ore** | `IRON_ORE` (World Bank) | 1960-01 to 2026-10 (802 cycles) | Monthly | Nominal USD/dmtu | CFR Qingdao (62% Fe fines) |
| **Crude Oil Brent** | `CRUDE_BRENT` (World Bank) | 1960-01 to 2026-10 (802 cycles) | Monthly | Nominal USD/barrel | Spot UK Brent 38° API |
| **Freight Index Proxy** | `PCU483111483111` (BLS / FRED) | 1988-12 to 2026-10 (461 cycles) | Monthly | Index Points (Dec 1988=100) | US Deep Sea Freight Transportation PPI |
| **East Coast Ports** | Ministry of Ports (`shipmin.gov.in`) | Active 2026 Registry | Static | Drafts, Berths, LOCODE | Paradip (`INPRT`), Vizag (`INVTZ`), Chennai (`INMAA`) |

> [!IMPORTANT]
> **No Silent Conversion:** The Freight Index Proxy is strictly reported in index points. Ocean chartering landed costs require explicit, transparent USD/tonne assumptions (default: \$19.20/mt for Capesize/Panamax long-haul).

---

## AI Forecasting Models & Tournament Results

Models are trained on observations up to `2025-10-01` and evaluated over a 12-month holdout and **13 rolling temporal walk-forward origins** across 1, 3, and 6-month horizons:

```
Temporal Origin:  [=== Train: 1988–2024 ===] -> [Test: 1m, 3m, 6m]
Origin + 1:       [==== Train: 1988–2024.1 ==] -> [Test: 1m, 3m, 6m]
Origin + 2:       [===== Train: 1988–2024.2 ===] -> [Test: 1m, 3m, 6m]
... (13 Total Origins, Zero Future Lookahead)
```

### Tournament Summary (Out-of-Sample Performance)

#### 1. Freight Index Proxy (`PCU483111483111`)
* **Selected Champion: `ARIMA(1,1,1)`**
  * Overall RMSE: **45.2036** | Overall MAE: **34.6959** | MAPE: **7.27%**
  * **Beats Naive Baseline**: Yes (**-0.54% error reduction** vs Naive 45.4473).
  * Outperformed across short and medium charter windows (1m and 3m).

#### 2. Australian Coal Spot Price (`$/mt`)
* **Selected Champion: `Naive Random Walk` ($y_{t+h} = y_t$)**
  * Overall RMSE: **14.0416** | Overall MAE: **10.4503**
  * Competitors: ARIMA (+4.27% error), SARIMA (+9.93% error), Prophet (+223.21% error).
  * **Domain Finding**: In highly liquid, arbitrage-efficient FOB spot coal markets, random walk persistence is mathematically superior to overfitted parametric curves.

---

## Deterministic Procurement Engine

The procurement engine computes landed cost into East Coast ports using exact, auditable accounting:

$$\text{Total Landed Cost (USD)} = Q \times \left( P_{\text{commodity}} + R_{\text{freight}} + C_{\text{handling}} \right) + C_{\text{other}}$$

$$\text{Total Landed Cost (INR)} = \text{Total Landed Cost (USD)} \times R_{\text{USD/INR}}$$

Where:
* $Q$: Cargo quantity (metric tons, e.g., 75,000 MT Panamax).
* $P_{\text{commodity}}$: Spot or forward model-predicted FOB price (\$/mt).
* $R_{\text{freight}}$: Vessel charter freight rate (\$/mt).
* $C_{\text{handling}}$: Discharge port terminal handling fee (\$/mt, e.g., \$4.50 at Paradip).
* $C_{\text{other}}$: Insurance, inspection, and port dues.
* $R_{\text{USD/INR}}$: USD to INR exchange rate (e.g., ₹84.50/\$).

### Forward Scenarios & Sensitivity Envelopes
* **3 Forward Windows**: Spot (Now), 1-Month Ahead ($t+1$), 3-Months Ahead ($t+3$).
* **95% Confidence Intervals**: High-band and low-band landed cost envelopes derived from model forecast standard errors.
* **Freight Sensitivity Analysis**: Automatic recalculation for $\pm 10\%$ freight swings.

---

## User Interface & Pinterest-Style Dashboard

The frontend is styled in a deep oceanic palette (`#070d18` midnight navy, cyan accents `#38bdf8`, emerald `#34d399`, and high-contrast polar white text):

* **Top Header & Circular Profile Avatar**:
  * Persistent top navigation bar.
  * Circular avatar dropdown showing logged-in user details, role badge, organization, and logout/re-login actions.
* **Pinterest-Style Model Masonry Deck**:
  * **ARIMA Capesize Carrier Card**: Illustrated with bulk carrier hull (`180,000 DWT`), ocean waves, and tournament gold champion badge.
  * **Naive Coastal Anchor Card**: Illustrated with harbor lighthouse and anchor graphic.
  * **SARIMA Panamax Navigator Card**: Illustrated with 12-month harmonic swell waves.
  * **Prophet Radar Card**: Illustrated with naval radar screen.
* **Live Fleet Dispatch Board**:
  * Live tracking cards for active vessels (`MV Paradip Star`, `MV Vizag Pioneer`, `MV Chennai Voyager`) showing voyage progress, sea-state, speed, and ETA.
* **High-Contrast Multi-Horizon Error Matrix**:
  * Deep navy card surface with explicit high-contrast typography (guaranteed zero white-on-white text).

---

## Database & Authentication

ExpoAI features normalized database schemas using **SQLAlchemy 2.x** and **Alembic** migrations:

### Pre-Seeded Default Accounts

| Email | Password | Full Name | Role | Organization / Station |
|---|---|---|---|---|
| `lead.analyst@expoai.in` | `expoai123!` | Captain Rajesh Sharma | Lead Chartering Analyst | Paradip Bulk Terminal Operations |
| `procurement.exec@expoai.in` | `expoai123!` | Ananya Deshmukh | Procurement Executive | Visakhapatnam Port Logistics |

---

## Quick Start Guide

### Option A: One-Command Local Runner (Recommended)

Run the included PowerShell script to verify environment, seed database, and launch both backend and frontend servers:

```powershell
powershell -ExecutionPolicy Bypass -File .\run_app.ps1
```

Once running:
* **Frontend Dashboard**: [http://localhost:5173](http://localhost:5173)
* **Backend OpenAPI Docs**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

### Option B: Production Docker Compose

Run the entire platform (PostgreSQL, FastAPI Backend, React/Nginx Frontend) in isolated Docker containers:

```bash
# 1. Copy Docker environment file
cp docker/.env.docker.example .env

# 2. Build and run containers in background
docker compose up --build -d

# 3. Check container status
docker compose ps
```

* **Frontend**: [http://localhost](http://localhost) (or port `5173`)
* **Backend**: [http://localhost:8000/docs](http://localhost:8000/docs)

---

### Option C: Manual Development Setup

#### 1. Backend Setup
```bash
# Create and activate Python 3.12 virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r backend/requirements.txt

# Run migrations & seed data
python -m backend.app.database.seed

# Start FastAPI server
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

#### 2. Frontend Setup
```bash
cd frontend

# Install Node dependencies
npm install

# Start Vite dev server
npm run dev -- --port 5173
```

---

## Automated Testing Suite

The repository contains 17 Python backend & ML tests and automated React frontend Vitest suites:

```bash
# Run all ML and Backend tests
pytest ml/tests/ backend/tests/ -v

# Run Frontend unit tests
cd frontend
npm test

# Run Frontend TypeScript check and production build
npm run build
```

---

## API Endpoints Reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/auth/login` | Authenticate user credentials and return JWT bearer token |
| `GET` | `/api/v1/auth/me` | Fetch active user profile from JWT session |
| `GET` | `/api/v1/health` | Service health status and database connection check |
| `GET` | `/api/v1/commodities` | List available commodities (Coal Australia, South Africa, Iron Ore) |
| `GET` | `/api/v1/commodities/{code}/history` | Historical price observations |
| `GET` | `/api/v1/commodities/{code}/forecast` | Time-series forecast with confidence envelope |
| `GET` | `/api/v1/freight/history` | Historical Deep Sea Freight PPI observations |
| `GET` | `/api/v1/freight/forecast` | Freight forecast using tournament champion ARIMA |
| `GET` | `/api/v1/models/metrics` | Rolling-origin tournament error metrics (MAE, RMSE, MAPE) |
| `GET` | `/api/v1/ports` | Receiving East Coast port specifications & discharge context |
| `POST` | `/api/v1/procurement/calculate` | Compute deterministic landed cost and scenario matrices |

---

## Repository Structure

```
ExpoAI/
├── .github/workflows/ci.yml       # GitHub Actions CI pipeline
├── backend/                       # Python 3.12 FastAPI REST backend
│   ├── alembic/                   # Database migrations
│   ├── app/
│   │   ├── api/v1/routes.py       # REST API endpoint definitions
│   │   ├── core/config.py         # Pydantic v2 settings & JWT config
│   │   ├── database/seed.py       # Idempotent database seeder
│   │   ├── models/entities.py     # SQLAlchemy 2.x ORM models
│   │   ├── schemas/api.py         # Pydantic request/response schemas
│   │   └── services/              # Auth, Forecast, Market, Procurement services
│   ├── requirements.txt           # Python package requirements
│   └── tests/                     # API, DB, and integration tests
├── data/                          # Untouched raw & aligned processed datasets
│   ├── processed/                 # Leakage-safe features and monthly market data
│   └── raw/                       # World Bank & FRED public CSVs
├── docker/                        # Containerization assets
│   ├── Dockerfile.backend         # Multi-stage Python 3.12-slim backend
│   ├── Dockerfile.frontend        # Multi-stage Node + Nginx alpine frontend
│   ├── nginx.conf                 # Nginx reverse proxy configuration
│   └── .env.docker.example        # Docker environment template
├── docker-compose.yml             # PostgreSQL + FastAPI + Frontend orchestration
├── docs/                          # Architecture, evaluation, and requirements docs
│   ├── DATA_SOURCE_CATALOG.md
│   ├── IMPLEMENTATION_STATUS.md
│   ├── MODEL_EVALUATION.md
│   ├── PROJECT_REQUIREMENTS.md
│   └── SYSTEM_ARCHITECTURE.md
├── frontend/                      # React 18 + Vite 6 + TypeScript dashboard
│   ├── src/
│   │   ├── components/            # AuthModal, ForecastChart, StatusViews
│   │   ├── context/AuthContext    # JWT session state management
│   │   ├── layouts/               # DashboardLayout with top maritime nav
│   │   ├── pages/                 # Overview, Freight, Commodities, Forecast Lab,
│   │   │                          # Procurement Planner, Model Metrics, Ports
│   │   └── services/api.ts        # Axios API client
│   └── package.json
├── ml/                            # Machine Learning pipeline
│   ├── artifacts/                 # Serialized .joblib models & metadata
│   ├── data_ingestion/            # World Bank, Freight proxy, Port modules
│   ├── evaluation/walk_forward.py # 13-origin rolling walk-forward tournament
│   ├── forecasting/               # Naive, ARIMA, SARIMA, Prophet trainers
│   └── preprocessing/             # Monotonicity, deduplication, feature engineering
└── run_app.ps1                    # One-command local runner script
```

---

## Governance & Disclaimers

1. **Academic & Operational Decision Support**: Forecasts and scenarios generated by ExpoAI are decision-support estimates. Actual vessel chartering contracts must be vetted against physical fixture reports and broker negotiations.
2. **Proxy Identification**: All deep sea shipping metrics are explicitly labeled as **Freight Index Proxy (US Deep Sea Freight PPI)**. If licensed Baltic Dry Index (BDI) data is acquired in the future, it can be loaded via `ml/data_ingestion/freight.py` without code changes.
3. **Reproducibility**: All model cuts are strictly partitioned at `2025-10-01` ensuring identical, deterministic evaluation.

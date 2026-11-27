"""FastAPI v1 REST API router."""

from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.app.core.config import Settings, get_settings
from backend.app.database.session import get_db
from backend.app.schemas.api import (
    AuthTokenResponse,
    CommodityHistoryResponse,
    CommodityInfo,
    ForecastRequest,
    ForecastResponse,
    ForecastRunSummary,
    FreightForecastRequest,
    FreightHistoryResponse,
    HealthResponse,
    ModelMetricItem,
    PortInfo,
    ProcurementCalculateRequest,
    ProcurementCalculateResponse,
    UserLoginRequest,
    UserRegisterRequest,
    UserResponse,
)
from backend.app.services import auth_service, forecast_service, market_service, procurement_service

router = APIRouter(prefix="/api/v1", tags=["v1"])


@router.post("/auth/register", response_model=AuthTokenResponse)
def register(payload: UserRegisterRequest, db: Session = Depends(get_db)) -> AuthTokenResponse:
    try:
        user = auth_service.register_user(
            db=db,
            email=payload.email,
            password=payload.password,
            full_name=payload.full_name,
            role=payload.role,
            organization=payload.organization,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    token = auth_service.create_access_token({"sub": str(user.id), "email": user.email})
    return AuthTokenResponse(
        access_token=token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            role=user.role,
            organization=user.organization,
        ),
    )


@router.post("/auth/login", response_model=AuthTokenResponse)
def login(payload: UserLoginRequest, db: Session = Depends(get_db)) -> AuthTokenResponse:
    user = auth_service.authenticate_user(db=db, email=payload.email, password=payload.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    token = auth_service.create_access_token({"sub": str(user.id), "email": user.email})
    return AuthTokenResponse(
        access_token=token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            role=user.role,
            organization=user.organization,
        ),
    )


@router.get("/health", response_model=HealthResponse)
def health_check(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> HealthResponse:
    db_ok = False
    try:
        db.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False
    return HealthResponse(
        status="ok" if db_ok else "degraded",
        app_name=settings.app_name,
        version=settings.app_version,
        database_connected=db_ok,
    )


@router.get("/commodities", response_model=list[CommodityInfo])
def get_commodities(db: Session = Depends(get_db)) -> list[CommodityInfo]:
    return [CommodityInfo(**row) for row in market_service.list_commodities(db)]


@router.get("/commodities/history", response_model=CommodityHistoryResponse)
def get_commodity_history(
    commodity: str = Query(default="coal_australia"),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    limit: int = Query(default=240, ge=1, le=1000),
    db: Session = Depends(get_db),
) -> CommodityHistoryResponse:
    try:
        res = market_service.get_commodity_history(db, commodity, start_date, end_date, limit)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return CommodityHistoryResponse(**res)


@router.get("/freight/history", response_model=FreightHistoryResponse)
def get_freight_history(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    limit: int = Query(default=240, ge=1, le=1000),
    db: Session = Depends(get_db),
) -> FreightHistoryResponse:
    res = market_service.get_freight_history(db, start_date, end_date, limit)
    return FreightHistoryResponse(**res)


@router.post("/forecast/commodity", response_model=ForecastResponse)
def forecast_commodity(
    payload: ForecastRequest,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ForecastResponse:
    try:
        res = forecast_service.generate_and_persist_forecast(
            db=db,
            project_root=settings.project_root,
            target_type="commodity",
            target_key=payload.target_key,
            model_name=payload.model_name,
            horizon_months=payload.horizon_months,
        )
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return ForecastResponse(**res)


@router.post("/forecast/freight", response_model=ForecastResponse)
def forecast_freight(
    payload: FreightForecastRequest,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ForecastResponse:
    try:
        res = forecast_service.generate_and_persist_forecast(
            db=db,
            project_root=settings.project_root,
            target_type="freight",
            target_key="freight_proxy",
            model_name=payload.model_name,
            horizon_months=payload.horizon_months,
        )
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return ForecastResponse(**res)


@router.get("/forecast/results", response_model=list[ForecastRunSummary])
def get_forecast_results(
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
) -> list[ForecastRunSummary]:
    return [ForecastRunSummary(**r) for r in forecast_service.list_recent_forecast_runs(db, limit)]


@router.get("/models/metrics", response_model=list[ModelMetricItem])
def get_model_metrics(
    target_key: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[ModelMetricItem]:
    return [ModelMetricItem(**m) for m in market_service.list_model_metrics(db, target_key)]


@router.post("/procurement/calculate", response_model=ProcurementCalculateResponse)
def calculate_procurement(
    payload: ProcurementCalculateRequest,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ProcurementCalculateResponse:
    try:
        res = procurement_service.calculate_procurement_scenarios(
            db=db,
            project_root=settings.project_root,
            commodity_code=payload.commodity_code,
            port_code=payload.port_code,
            cargo_quantity_mt=payload.cargo_quantity_mt,
            freight_rate_usd_per_mt=payload.freight_rate_usd_per_mt,
            commodity_price_usd_per_mt=payload.commodity_price_usd_per_mt,
            port_handling_usd_per_mt=payload.port_handling_usd_per_mt,
            other_charges_usd=payload.other_charges_usd,
            usd_inr_rate=payload.usd_inr_rate,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return ProcurementCalculateResponse(**res)


@router.get("/ports", response_model=list[PortInfo])
def get_ports(db: Session = Depends(get_db)) -> list[PortInfo]:
    return [PortInfo(**p) for p in market_service.list_ports(db)]

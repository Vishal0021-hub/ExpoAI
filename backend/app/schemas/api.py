"""Pydantic v2 request and response schemas for ExpoAI REST API."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    database_connected: bool


class UserRegisterRequest(BaseModel):
    email: str
    password: str
    full_name: str
    role: str = "Procurement Analyst"
    organization: str = "East Coast Chartering Group"


class UserLoginRequest(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    organization: str


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class CommodityInfo(BaseModel):
    code: str
    name: str
    unit: str
    source_name: str


class TimeSeriesPoint(BaseModel):
    date: str
    value: float


class CommodityHistoryResponse(BaseModel):
    commodity_code: str
    commodity_name: str
    unit: str
    count: int
    data: list[TimeSeriesPoint]


class FreightHistoryResponse(BaseModel):
    series_id: str
    label: str
    unit: str
    count: int
    data: list[TimeSeriesPoint]


class ForecastRequest(BaseModel):
    target_key: str = Field(default="coal_australia")
    model_name: str | None = Field(default=None, description="naive, arima, sarima, or prophet")
    horizon_months: int = Field(default=6, ge=1, le=6)


class FreightForecastRequest(BaseModel):
    model_name: str | None = Field(default=None, description="naive, arima, sarima, or prophet")
    horizon_months: int = Field(default=6, ge=1, le=6)


class ForecastPointSchema(BaseModel):
    horizon_month: int
    forecast_date: str
    predicted_value: float
    lower_bound: float
    upper_bound: float


class ForecastResponse(BaseModel):
    run_id: int
    target_type: str
    target_key: str
    target_label: str
    unit: str
    model_name: str
    train_cutoff_date: str
    forecasts: list[ForecastPointSchema]


class ForecastRunSummary(BaseModel):
    run_id: int
    target_type: str
    target_key: str
    model_name: str
    train_cutoff_date: str
    created_at: str
    forecasts: list[ForecastPointSchema]


class ModelMetricItem(BaseModel):
    target_key: str
    model_name: str
    horizon: str
    mae: float
    rmse: float
    mape_pct: float | None
    beats_naive_rmse: bool
    is_selected: bool


class PortInfo(BaseModel):
    port_code: str
    port_name: str
    short_name: str
    state: str
    coast: str
    latitude: float
    longitude: float
    major_bulk_commodities: list[str]
    cargo_handling_context: str
    source_url: str


class ProcurementCalculateRequest(BaseModel):
    commodity_code: str = Field(default="coal_australia")
    port_code: str = Field(default="INPRT")
    cargo_quantity_mt: float = Field(gt=0, le=1_000_000)
    commodity_price_usd_per_mt: float | None = Field(default=None, gt=0)
    freight_rate_usd_per_mt: float = Field(
        gt=0,
        description="User-provided or clearly labelled assumed ocean freight rate in USD/tonne.",
    )
    port_handling_usd_per_mt: float = Field(default=0.0, ge=0)
    other_charges_usd: float = Field(default=0.0, ge=0)
    usd_inr_rate: float | None = Field(default=None, gt=0)


class ScenarioBandCost(BaseModel):
    commodity_price_usd_per_mt: float
    commodity_cost_usd: float
    freight_cost_usd: float
    additional_costs_usd: float
    total_landed_cost_usd: float
    total_landed_cost_inr: float | None


class ProcurementScenarioItem(BaseModel):
    scenario_label: str
    horizon_months: int
    target_date: str
    central: ScenarioBandCost
    low_band: ScenarioBandCost
    high_band: ScenarioBandCost
    delta_vs_now_usd: float
    delta_vs_now_pct: float


class ProcurementCalculateResponse(BaseModel):
    commodity_code: str
    port_code: str
    cargo_quantity_mt: float
    freight_rate_usd_per_mt: float
    assumptions_and_disclaimers: list[str]
    scenarios: list[ProcurementScenarioItem]
    decision_insights: list[str]
    metadata: dict[str, Any] = Field(default_factory=dict)

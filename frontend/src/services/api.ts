import axios from "axios";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/v1";

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
});

export interface TimeSeriesPoint {
  date: string;
  value: number;
}

export interface CommodityInfo {
  code: string;
  name: string;
  unit: string;
  source_name: string;
}

export interface CommodityHistoryResponse {
  commodity_code: string;
  commodity_name: string;
  unit: string;
  count: number;
  data: TimeSeriesPoint[];
}

export interface FreightHistoryResponse {
  series_id: string;
  label: string;
  unit: string;
  count: number;
  data: TimeSeriesPoint[];
}

export interface ForecastPoint {
  horizon_month: number;
  forecast_date: string;
  predicted_value: number;
  lower_bound: number;
  upper_bound: number;
}

export interface ForecastResponse {
  run_id: number;
  target_type: string;
  target_key: string;
  target_label: string;
  unit: string;
  model_name: string;
  train_cutoff_date: string;
  forecasts: ForecastPoint[];
}

export interface ModelMetricItem {
  target_key: string;
  model_name: string;
  horizon: string;
  mae: number;
  rmse: number;
  mape_pct: number | null;
  beats_naive_rmse: boolean;
  is_selected: boolean;
}

export interface PortInfo {
  port_code: string;
  port_name: string;
  short_name: string;
  state: string;
  coast: string;
  latitude: number;
  longitude: number;
  major_bulk_commodities: string[];
  cargo_handling_context: string;
  source_url: string;
}

export interface ScenarioBandCost {
  commodity_price_usd_per_mt: number;
  commodity_cost_usd: number;
  freight_cost_usd: number;
  additional_costs_usd: number;
  total_landed_cost_usd: number;
  total_landed_cost_inr: number | null;
}

export interface ProcurementScenarioItem {
  scenario_label: string;
  horizon_months: number;
  target_date: string;
  central: ScenarioBandCost;
  low_band: ScenarioBandCost;
  high_band: ScenarioBandCost;
  delta_vs_now_usd: number;
  delta_vs_now_pct: number;
}

export interface ProcurementCalculateRequest {
  commodity_code: string;
  port_code: string;
  cargo_quantity_mt: number;
  commodity_price_usd_per_mt?: number | null;
  freight_rate_usd_per_mt: number;
  port_handling_usd_per_mt: number;
  other_charges_usd: number;
  usd_inr_rate?: number | null;
}

export interface ProcurementCalculateResponse {
  commodity_code: string;
  port_code: string;
  cargo_quantity_mt: number;
  freight_rate_usd_per_mt: number;
  assumptions_and_disclaimers: string[];
  scenarios: ProcurementScenarioItem[];
  decision_insights: string[];
  metadata: Record<string, unknown>;
}

export const expoApi = {
  health: () => apiClient.get("/health").then((r) => r.data),
  getCommodities: () =>
    apiClient.get<CommodityInfo[]>("/commodities").then((r) => r.data),
  getCommodityHistory: (commodity: string, limit = 60, startDate?: string, endDate?: string) =>
    apiClient
      .get<CommodityHistoryResponse>("/commodities/history", {
        params: { commodity, limit, start_date: startDate || undefined, end_date: endDate || undefined },
      })
      .then((r) => r.data),
  getFreightHistory: (limit = 60, startDate?: string, endDate?: string) =>
    apiClient
      .get<FreightHistoryResponse>("/freight/history", {
        params: { limit, start_date: startDate || undefined, end_date: endDate || undefined },
      })
      .then((r) => r.data),
  forecastCommodity: (target_key: string, horizon_months = 6, model_name?: string) =>
    apiClient
      .post<ForecastResponse>("/forecast/commodity", {
        target_key,
        horizon_months,
        model_name: model_name || null,
      })
      .then((r) => r.data),
  forecastFreight: (horizon_months = 6, model_name?: string) =>
    apiClient
      .post<ForecastResponse>("/forecast/freight", {
        horizon_months,
        model_name: model_name || null,
      })
      .then((r) => r.data),
  getForecastResults: (limit = 10) =>
    apiClient.get("/forecast/results", { params: { limit } }).then((r) => r.data),
  getModelMetrics: (target_key?: string) =>
    apiClient
      .get<ModelMetricItem[]>("/models/metrics", {
        params: target_key ? { target_key } : undefined,
      })
      .then((r) => r.data),
  getPorts: () => apiClient.get<PortInfo[]>("/ports").then((r) => r.data),
  calculateProcurement: (payload: ProcurementCalculateRequest) =>
    apiClient
      .post<ProcurementCalculateResponse>("/procurement/calculate", payload)
      .then((r) => r.data),
  login: (email: string, password: string) =>
    apiClient
      .post<{ access_token: string; user: { id: number; email: string; full_name: string; role: string; organization: string } }>(
        "/auth/login",
        { email, password }
      )
      .then((r) => r.data),
  register: (email: string, password: string, full_name: string, role?: string, organization?: string) =>
    apiClient
      .post<{ access_token: string; user: { id: number; email: string; full_name: string; role: string; organization: string } }>(
        "/auth/register",
        { email, password, full_name, role, organization }
      )
      .then((r) => r.data),
};

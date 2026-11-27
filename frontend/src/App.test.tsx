import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import App from "./App";

vi.mock("./services/api", () => ({
  expoApi: {
    getCommodityHistory: vi.fn().mockResolvedValue({
      commodity_code: "coal_australia",
      commodity_name: "Coal, Australian",
      unit: "$/mt",
      count: 1,
      data: [{ date: "2026-10-01", value: 135.5 }],
    }),
    getFreightHistory: vi.fn().mockResolvedValue({
      series_id: "PCU483111483111",
      label: "Freight Index Proxy (US Deep Sea Freight PPI)",
      unit: "Index (Jun 1988 = 100)",
      count: 1,
      data: [{ date: "2026-10-01", value: 572.97 }],
    }),
    forecastCommodity: vi.fn().mockResolvedValue({
      run_id: 1,
      target_type: "commodity",
      target_key: "coal_australia",
      target_label: "Coal, Australian",
      unit: "$/mt",
      model_name: "naive",
      train_cutoff_date: "2025-10-01",
      forecasts: [
        {
          horizon_month: 1,
          forecast_date: "2025-11-01",
          predicted_value: 140.0,
          lower_bound: 110.0,
          upper_bound: 160.0,
        },
      ],
    }),
    forecastFreight: vi.fn().mockResolvedValue({
      run_id: 2,
      target_type: "freight",
      target_key: "freight_proxy",
      target_label: "Freight Index Proxy (US Deep Sea Freight PPI)",
      unit: "Index (Jun 1988 = 100)",
      model_name: "arima",
      train_cutoff_date: "2025-10-01",
      forecasts: [
        {
          horizon_month: 1,
          forecast_date: "2025-11-01",
          predicted_value: 570.0,
          lower_bound: 540.0,
          upper_bound: 600.0,
        },
      ],
    }),
    getPorts: vi.fn().mockResolvedValue([
      {
        port_code: "INPRT",
        port_name: "Paradip Port Authority",
        short_name: "Paradip",
        state: "Odisha",
        coast: "East Coast of India",
        latitude: 20.26,
        longitude: 86.67,
        major_bulk_commodities: ["Thermal Coal"],
        cargo_handling_context: "Deep-water port",
        source_url: "https://shipmin.gov.in/",
      },
    ]),
    calculateProcurement: vi.fn().mockResolvedValue({
      commodity_code: "coal_australia",
      port_code: "INPRT",
      cargo_quantity_mt: 50000,
      freight_rate_usd_per_mt: 18.5,
      assumptions_and_disclaimers: ["Freight rate is an explicit user-provided assumption."],
      scenarios: [],
      decision_insights: ["Cost structure now: Commodity 80%"],
      metadata: {},
    }),
  },
}));

describe("ExpoAI Dashboard", () => {
  it("renders navigation and overview KPI cards from mocked API", async () => {
    render(<App />);
    expect(screen.getByText("ExpoAI")).toBeInTheDocument();
    expect(screen.getAllByText("Procurement Planner")[0]).toBeInTheDocument();
    expect(screen.getAllByText("Model Metrics")[0]).toBeInTheDocument();
    expect(await screen.findByText("$135.50/mt")).toBeInTheDocument();
    expect(await screen.findByText("572.97")).toBeInTheDocument();
  });
});

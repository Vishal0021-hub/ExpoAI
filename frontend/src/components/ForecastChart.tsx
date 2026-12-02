import React from "react";
import {
  Area,
  CartesianGrid,
  ComposedChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { ForecastPoint, TimeSeriesPoint } from "../services/api";

interface ChartRow {
  date: string;
  actual?: number;
  predicted?: number;
  band?: [number, number];
}

export const ForecastChart: React.FC<{
  title: string;
  unit: string;
  history: TimeSeriesPoint[];
  forecasts?: ForecastPoint[];
  height?: number;
}> = ({ title, unit, history, forecasts = [], height = 300 }) => {
  const rows: ChartRow[] = history.map((h) => ({
    date: h.date,
    actual: h.value,
  }));

  if (forecasts.length > 0 && history.length > 0) {
    const last = history[history.length - 1];
    rows[rows.length - 1] = {
      ...rows[rows.length - 1],
      predicted: last.value,
      band: [last.value, last.value],
    };
  }

  for (const f of forecasts) {
    rows.push({
      date: f.forecast_date,
      predicted: f.predicted_value,
      band: [f.lower_bound, f.upper_bound],
    });
  }

  return (
    <div className="rounded-3xl border border-slate-200/80 bg-white p-7 shadow-sm">
      <div className="mb-5 flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-4">
        <div>
          <h3 className="text-xl font-bold text-slate-900 tracking-tight">{title}</h3>
          <p className="text-sm text-slate-500 mt-0.5">Historical observations with 95% forward uncertainty envelope</p>
        </div>
        <span className="rounded-full bg-sky-50 border border-sky-200 px-4 py-1.5 text-xs sm:text-sm font-bold text-sky-800">
          Unit: {unit}
        </span>
      </div>

      <div style={{ height: `${height}px` }} className="w-full">
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={rows} margin={{ top: 10, right: 15, left: -5, bottom: 0 }}>
            <defs>
              <linearGradient id="skyArea" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#0ea5e9" stopOpacity={0.25} />
                <stop offset="95%" stopColor="#0ea5e9" stopOpacity={0.0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#F1F5F9" vertical={false} />
            <XAxis
              dataKey="date"
              stroke="#94A3B8"
              tick={{ fontSize: 11, fill: "#64748B" }}
              axisLine={false}
              tickLine={false}
              minTickGap={28}
            />
            <YAxis
              stroke="#94A3B8"
              tick={{ fontSize: 11, fill: "#64748B" }}
              axisLine={false}
              tickLine={false}
              width={52}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "#0F172A",
                borderColor: "#0284C7",
                borderRadius: "0.75rem",
                color: "#FFFFFF",
                fontSize: "12px",
                boxShadow: "0 10px 25px -5px rgba(0, 0, 0, 0.25)",
              }}
            />
            <Area
              type="monotone"
              dataKey="band"
              name="95% Confidence Band"
              stroke="none"
              fill="url(#skyArea)"
            />
            <Line
              type="monotone"
              dataKey="actual"
              name="Actual Observation"
              stroke="#0369A1"
              strokeWidth={2.5}
              dot={false}
            />
            <Line
              type="monotone"
              dataKey="predicted"
              name="Model Forecast"
              stroke="#0284C7"
              strokeWidth={2.5}
              strokeDasharray="5 5"
              dot={{ r: 3, fill: "#0284C7", strokeWidth: 0 }}
            />
          </ComposedChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

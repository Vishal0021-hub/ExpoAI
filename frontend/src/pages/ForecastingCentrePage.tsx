import React, { useEffect, useState } from "react";
import { BarChart3 } from "lucide-react";
import { ForecastChart } from "../components/ForecastChart";
import { ErrorState, LoadingState } from "../components/StatusViews";
import {
  expoApi,
  type ForecastResponse,
  type TimeSeriesPoint,
} from "../services/api";

export const ForecastingCentrePage: React.FC = () => {
  const [target, setTarget] = useState<"coal_australia" | "freight_proxy">("coal_australia");
  const [modelName, setModelName] = useState<string>("");
  const [horizon, setHorizon] = useState<number>(6);
  const [history, setHistory] = useState<TimeSeriesPoint[]>([]);
  const [forecast, setForecast] = useState<ForecastResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const runForecast = async () => {
    setLoading(true);
    setError(null);
    try {
      if (target === "coal_australia") {
        const [hist, fc] = await Promise.all([
          expoApi.getCommodityHistory("coal_australia", 36),
          expoApi.forecastCommodity("coal_australia", horizon, modelName || undefined),
        ]);
        setHistory(hist.data);
        setForecast(fc);
      } else {
        const [hist, fc] = await Promise.all([
          expoApi.getFreightHistory(36),
          expoApi.forecastFreight(horizon, modelName || undefined),
        ]);
        setHistory(hist.data);
        setForecast(fc);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to run forecast");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void runForecast();
  }, [target, modelName, horizon]);

  return (
    <div className="space-y-8">
      {/* Interactive Controls Bar — Clean Light Theme */}
      <div className="flex flex-wrap items-center justify-between gap-6 rounded-3xl border border-slate-100 bg-white p-7 md:p-8 shadow-sm">
        <div>
          <div className="flex items-center gap-2 text-sky-600 text-xs sm:text-sm font-bold uppercase tracking-wider">
            <BarChart3 className="h-5 w-5" />
            <span>Interactive Time-Series Sandbox</span>
          </div>
          <h2 className="mt-1.5 text-3xl font-black tracking-tight text-slate-900">
            Target &amp; Algorithm Laboratory
          </h2>
          <p className="mt-1.5 text-sm text-slate-500">
            Dynamically query model forecast weights and inspect forward uncertainty intervals.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-4">
          <div className="flex flex-col">
            <label className="text-xs font-bold text-slate-600 uppercase">Target Series</label>
            <select
              aria-label="Forecast target"
              value={target}
              onChange={(e) => setTarget(e.target.value as "coal_australia" | "freight_proxy")}
              className="mt-1.5 rounded-2xl border border-slate-200 bg-slate-50/50 px-4 py-2.5 text-sm font-bold text-slate-800 focus:border-sky-500 focus:outline-none"
            >
              <option value="coal_australia">Coal, Australian ($/mt)</option>
              <option value="freight_proxy">Freight Index Proxy (US Deep Sea PPI)</option>
            </select>
          </div>

          <div className="flex flex-col">
            <label className="text-xs font-bold text-slate-600 uppercase">Model Selection</label>
            <select
              aria-label="Model selection"
              value={modelName}
              onChange={(e) => setModelName(e.target.value)}
              className="mt-1.5 rounded-2xl border border-slate-200 bg-slate-50/50 px-4 py-2.5 text-sm font-bold text-slate-800 focus:border-sky-500 focus:outline-none"
            >
              <option value="">Default (Tournament Champion)</option>
              <option value="naive">Naive Random Walk (Benchmark)</option>
              <option value="arima">ARIMA (1,1,1)</option>
              <option value="sarima">SARIMA (1,1,1)(1,0,1)₁₂</option>
              <option value="prophet">Prophet (Bayesian)</option>
            </select>
          </div>

          <div className="flex flex-col">
            <label className="text-xs font-bold text-slate-600 uppercase">Horizon</label>
            <select
              aria-label="Forecast horizon"
              value={horizon}
              onChange={(e) => setHorizon(Number(e.target.value))}
              className="mt-1.5 rounded-2xl border border-slate-200 bg-slate-50/50 px-4 py-2.5 text-sm font-bold text-slate-800 focus:border-sky-500 focus:outline-none"
            >
              <option value={1}>1 Month Ahead</option>
              <option value={3}>3 Months Ahead</option>
              <option value={6}>6 Months Ahead</option>
              <option value={12}>12 Months Ahead</option>
            </select>
          </div>
        </div>
      </div>

      {loading && <LoadingState label="Computing forward time-series prediction..." />}
      {error && <ErrorState message={error} onRetry={runForecast} />}

      {!loading && !error && forecast && (
        <>
          <ForecastChart
            title={`${forecast.target_label} — ${forecast.model_name.toUpperCase()} Model`}
            unit={forecast.unit}
            history={history}
            forecasts={forecast.forecasts}
            height={440}
          />

          {/* Forward Horizon Matrix */}
          <div className="overflow-hidden rounded-3xl border border-slate-100 bg-white shadow-sm">
            <div className="border-b border-slate-100 bg-slate-50/60 px-7 py-5 flex items-center justify-between">
              <h3 className="text-base font-bold uppercase tracking-wider text-slate-800">
                Forward Horizon Forecast Points
              </h3>
              <span className="text-xs sm:text-sm font-mono font-semibold text-sky-700 bg-sky-50 px-4 py-1.5 rounded-full border border-sky-100">
                Training Cutoff: {forecast.train_cutoff_date}
              </span>
            </div>
            <div className="overflow-x-auto">
              <table className="min-w-full text-left text-base">
                <thead className="bg-slate-50 text-xs sm:text-sm font-bold uppercase tracking-wider text-slate-500 border-b border-slate-100">
                  <tr>
                    <th className="px-7 py-4">Horizon</th>
                    <th className="px-7 py-4">Forecast Date</th>
                    <th className="px-7 py-4">Predicted Point</th>
                    <th className="px-7 py-4">Lower 95% Bound</th>
                    <th className="px-7 py-4">Upper 95% Bound</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 bg-white">
                  {forecast.forecasts.map((pt) => (
                    <tr key={pt.horizon_month} className="hover:bg-slate-50/80 transition">
                      <td className="px-7 py-4 font-bold text-sky-700">+{pt.horizon_month}m</td>
                      <td className="px-7 py-4 text-slate-600 font-mono">{pt.forecast_date}</td>
                      <td className="px-7 py-4 font-black text-slate-900 font-mono text-lg">
                        {pt.predicted_value.toFixed(2)}
                      </td>
                      <td className="px-7 py-4 text-slate-600 font-mono">{pt.lower_bound.toFixed(2)}</td>
                      <td className="px-7 py-4 text-slate-600 font-mono">{pt.upper_bound.toFixed(2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
};

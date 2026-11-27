import React, { useEffect, useState } from "react";
import { Ship } from "lucide-react";
import { ForecastChart } from "../components/ForecastChart";
import { EmptyState, ErrorState, LoadingState } from "../components/StatusViews";
import { expoApi, type FreightHistoryResponse } from "../services/api";

export const FreightMarketPage: React.FC = () => {
  const [months, setMonths] = useState(60);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [data, setData] = useState<FreightHistoryResponse | null>(null);

  const load = async (limit: number) => {
    setLoading(true);
    setError(null);
    try {
      const res = await expoApi.getFreightHistory(limit);
      setData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load freight data");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load(months);
  }, [months]);

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-3xl border border-slate-100 bg-white p-6 shadow-sm">
        <div>
          <div className="flex items-center gap-2 text-sky-600 text-xs font-bold uppercase tracking-wider">
            <Ship className="h-4 w-4" />
            <span>Ocean Dry Bulk Freight Dynamics</span>
          </div>
          <h2 className="mt-1 text-2xl font-black tracking-tight text-slate-900">
            Freight Index Historical Trends
          </h2>
          <p className="mt-1 text-xs text-slate-500">
            Series: Freight Index Proxy (US Deep Sea Freight PPI, PCU483111483111) — Reported in index points, never USD/tonne.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <label className="text-xs font-bold text-slate-600">Window:</label>
          <select
            aria-label="History window"
            value={months}
            onChange={(e) => setMonths(Number(e.target.value))}
            className="rounded-full border border-slate-200 bg-slate-50/50 px-4 py-2 text-xs font-bold text-slate-800 focus:border-sky-500 focus:outline-none"
          >
            <option value={24}>Last 24 Months</option>
            <option value={60}>Last 60 Months</option>
            <option value={120}>Last 120 Months</option>
            <option value={240}>Last 240 Months</option>
          </select>
        </div>
      </div>

      {loading && <LoadingState label="Fetching ocean freight index time series..." />}
      {error && <ErrorState message={error} onRetry={() => load(months)} />}
      {!loading && !error && data && data.data.length === 0 && (
        <EmptyState title="No freight observations found" />
      )}
      {!loading && !error && data && data.data.length > 0 && (
        <ForecastChart
          title={data.label}
          unit={data.unit}
          history={data.data}
          height={380}
        />
      )}
    </div>
  );
};

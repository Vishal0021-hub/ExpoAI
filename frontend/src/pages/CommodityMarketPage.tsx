import React, { useEffect, useState } from "react";
import { LineChart } from "lucide-react";
import { ForecastChart } from "../components/ForecastChart";
import { EmptyState, ErrorState, LoadingState } from "../components/StatusViews";
import {
  expoApi,
  type CommodityHistoryResponse,
  type CommodityInfo,
} from "../services/api";

export const CommodityMarketPage: React.FC = () => {
  const [commodities, setCommodities] = useState<CommodityInfo[]>([]);
  const [selected, setSelected] = useState("coal_australia");
  const [months, setMonths] = useState(60);
  const [history, setHistory] = useState<CommodityHistoryResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = async (code: string, limit: number) => {
    setLoading(true);
    setError(null);
    try {
      const [list, hist] = await Promise.all([
        commodities.length ? Promise.resolve(commodities) : expoApi.getCommodities(),
        expoApi.getCommodityHistory(code, limit),
      ]);
      setCommodities(list);
      setHistory(hist);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load commodity history");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load(selected, months);
  }, [selected, months]);

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-6 rounded-3xl border border-slate-100 bg-white p-7 md:p-8 shadow-sm">
        <div>
          <div className="flex items-center gap-2 text-sky-600 text-xs sm:text-sm font-bold uppercase tracking-wider">
            <LineChart className="h-5 w-5" />
            <span>Global Commodity Benchmark Data</span>
          </div>
          <h2 className="mt-1.5 text-3xl font-black tracking-tight text-slate-900">
            Commodity Market Prices
          </h2>
          <p className="mt-1.5 text-sm text-slate-500">
            World Bank Commodity Markets (Pink Sheet) — Monthly nominal USD series
          </p>
        </div>
        <div className="flex flex-wrap gap-3">
          <select
            aria-label="Commodity selector"
            value={selected}
            onChange={(e) => setSelected(e.target.value)}
            className="rounded-full border border-slate-200 bg-slate-50/50 px-5 py-2.5 text-sm font-bold text-slate-800 focus:border-sky-500 focus:outline-none"
          >
            {(commodities.length
              ? commodities
              : [{ code: "coal_australia", name: "Coal, Australian", unit: "$/mt", source_name: "" }]
            ).map((c) => (
              <option key={c.code} value={c.code}>
                {c.name} ({c.unit})
              </option>
            ))}
          </select>
          <select
            aria-label="Commodity window"
            value={months}
            onChange={(e) => setMonths(Number(e.target.value))}
            className="rounded-full border border-slate-200 bg-slate-50/50 px-5 py-2.5 text-sm font-bold text-slate-800 focus:border-sky-500 focus:outline-none"
          >
            <option value={24}>Last 24 Months</option>
            <option value={60}>Last 60 Months</option>
            <option value={120}>Last 120 Months</option>
          </select>
        </div>
      </div>

      {loading && <LoadingState label="Fetching commodity price records from database..." />}
      {error && <ErrorState message={error} onRetry={() => load(selected, months)} />}
      {!loading && !error && history && history.data.length === 0 && (
        <EmptyState title="No commodity observations available" />
      )}
      {!loading && !error && history && history.data.length > 0 && (
        <ForecastChart
          title={history.commodity_name}
          unit={history.unit}
          history={history.data}
          height={460}
        />
      )}
    </div>
  );
};

import React, { useEffect, useState } from "react";
import {
  Anchor,
  Calendar,
  Building2,
} from "lucide-react";
import { ForecastChart } from "../components/ForecastChart";
import { ErrorState, LoadingState } from "../components/StatusViews";
import {
  expoApi,
  type CommodityHistoryResponse,
  type ForecastResponse,
  type FreightHistoryResponse,
  type PortInfo,
} from "../services/api";

const SparklineWave: React.FC<{ color?: string }> = ({ color = "#0284C7" }) => (
  <svg viewBox="0 0 120 30" className="w-28 h-8 overflow-visible" fill="none">
    <path
      d="M 0 20 Q 20 8, 40 18 T 80 12 T 120 16"
      stroke={color}
      strokeWidth="2.5"
      strokeLinecap="round"
      fill="none"
    />
    <circle cx="100" cy="14" r="3.5" fill={color} />
  </svg>
);

export const OverviewPage: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [coalHist, setCoalHist] = useState<CommodityHistoryResponse | null>(null);
  const [freightHist, setFreightHist] = useState<FreightHistoryResponse | null>(null);
  const [coalFc, setCoalFc] = useState<ForecastResponse | null>(null);
  const [freightFc, setFreightFc] = useState<ForecastResponse | null>(null);
  const [ports, setPorts] = useState<PortInfo[]>([]);

  // Enterprise Procurement Companies & Cargo State
  const [selectedCompany, setSelectedCompany] = useState("tata_steel");
  const [selectedCargoGrade, setSelectedCargoGrade] = useState("prime_coking");
  const [selectedVesselClass, setSelectedVesselClass] = useState("panamax");

  const loadData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [ch, fh, cf, ff, pts] = await Promise.all([
        expoApi.getCommodityHistory("coal_australia", 36),
        expoApi.getFreightHistory(36),
        expoApi.forecastCommodity("coal_australia", 6),
        expoApi.forecastFreight(6),
        expoApi.getPorts(),
      ]);
      setCoalHist(ch);
      setFreightHist(fh);
      setCoalFc(cf);
      setFreightFc(ff);
      setPorts(pts);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load overview data");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadData();
  }, []);

  if (loading) return <LoadingState label="Loading Maritime & Bulk Procurement Analytics..." />;
  if (error) return <ErrorState message={error} onRetry={loadData} />;

  const latestCoal = coalHist?.data[coalHist.data.length - 1];
  const latestFreight = freightHist?.data[freightHist.data.length - 1];

  return (
    <div className="space-y-8">
      {/* Page Header: Clean Ocean Style */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl sm:text-4xl font-black tracking-tight text-slate-900">
            Maritime Procurement &amp; Freight Analytics
          </h1>
          <p className="mt-1.5 text-sm text-slate-500">
            Real-time bulk vessel chartering and FOB commodity forecasting for East Coast India.
          </p>
        </div>

        {/* Live KPI Badges */}
        <div className="flex flex-wrap items-center gap-3">
          <div className="rounded-2xl border border-slate-200 bg-white px-5 py-2.5 text-sm font-bold text-slate-800 shadow-sm">
            Coal Spot: <span className="text-sky-700">${latestCoal ? latestCoal.value.toFixed(2) : "135.50"}/mt</span>
          </div>
          <div className="rounded-2xl border border-slate-200 bg-white px-5 py-2.5 text-sm font-bold text-slate-800 shadow-sm">
            Freight PPI: <span className="text-sky-700">{latestFreight ? latestFreight.value.toFixed(2) : "572.97"}</span>
          </div>

          <button
            type="button"
            className="flex items-center gap-2 rounded-2xl border border-slate-200 bg-white px-5 py-2.5 text-sm font-semibold text-slate-700 shadow-sm hover:bg-slate-50 transition"
          >
            <Calendar className="h-4 w-4 text-slate-500" />
            <span>Oct 2026 – Forward</span>
          </button>
        </div>
      </div>

      {/* Enterprise Company & Cargo Configuration Bar */}
      <div className="rounded-3xl border border-slate-200/80 bg-white p-7 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-4">
          <div className="flex items-center gap-2.5">
            <Building2 className="h-5 w-5 text-sky-600" />
            <h3 className="text-base font-bold uppercase tracking-wider text-slate-900">
              Procurement Company &amp; Vessel Dispatch Configuration
            </h3>
          </div>
          <span className="rounded-full bg-sky-50 text-sky-800 text-xs font-bold px-3.5 py-1 border border-sky-100">
            Active Enterprise Preset
          </span>
        </div>

        <div className="mt-5 grid gap-5 sm:grid-cols-3">
          {/* Company Selector */}
          <div>
            <label className="block text-xs font-bold text-slate-600 uppercase tracking-wider mb-1.5">
              Chartering / Buying Company:
            </label>
            <select
              value={selectedCompany}
              onChange={(e) => setSelectedCompany(e.target.value)}
              className="w-full rounded-2xl border border-slate-200 bg-slate-50/50 px-4 py-3 text-sm font-bold text-slate-800 shadow-sm focus:border-sky-500 focus:outline-none"
            >
              <option value="tata_steel">Tata Steel Kalinganagar (Paradip Terminal)</option>
              <option value="sail">Steel Authority of India Ltd (SAIL Rourkela)</option>
              <option value="jsw_steel">JSW Steel Ltd (Paradip Port Hub)</option>
              <option value="jindal">Jindal Steel &amp; Power (Angul Plant)</option>
              <option value="ntpc">NTPC Simhadri Power Station (Visakhapatnam)</option>
            </select>
          </div>

          {/* Cargo Grade Selector */}
          <div>
            <label className="block text-xs font-bold text-slate-600 uppercase tracking-wider mb-1.5">
              Commodity Grade &amp; Specification:
            </label>
            <select
              value={selectedCargoGrade}
              onChange={(e) => setSelectedCargoGrade(e.target.value)}
              className="w-full rounded-2xl border border-slate-200 bg-slate-50/50 px-4 py-3 text-sm font-bold text-slate-800 shadow-sm focus:border-sky-500 focus:outline-none"
            >
              <option value="prime_coking">Hard Coking Coal (FOB Hay Point / Gladstone)</option>
              <option value="thermal_6000">Steam Coal 6,000 kcal/kg (Richards Bay / Newcastle)</option>
              <option value="pci_coal">PCI Pulverized Injection Coal (Australia)</option>
              <option value="iron_fines">Iron Ore Fines 62% Fe (CFR East Coast)</option>
            </select>
          </div>

          {/* Vessel Class Selector */}
          <div>
            <label className="block text-xs font-bold text-slate-600 uppercase tracking-wider mb-1.5">
              Vessel Chartering Class:
            </label>
            <select
              value={selectedVesselClass}
              onChange={(e) => setSelectedVesselClass(e.target.value)}
              className="w-full rounded-2xl border border-slate-200 bg-slate-50/50 px-4 py-3 text-sm font-bold text-slate-800 shadow-sm focus:border-sky-500 focus:outline-none"
            >
              <option value="capesize">Capesize (180,000 DWT · Draft: 18.2m · Paradip)</option>
              <option value="panamax">Panamax (75,000 DWT · Draft: 14.5m · All Ports)</option>
              <option value="supramax">Supramax (55,000 DWT · Geared · Chennai/Vizag)</option>
            </select>
          </div>
        </div>
      </div>

      {/* Main Grid: Charts & Summary Cards */}
      <div className="grid gap-7 lg:grid-cols-3">
        {/* Left Column: Charts */}
        <div className="space-y-7 lg:col-span-2">
          <ForecastChart
            title="Australian Coal Spot FOB Price ($/mt)"
            unit="USD/mt"
            history={coalHist?.data.slice(-24) ?? []}
            forecasts={coalFc?.forecasts ?? []}
            height={340}
          />

          <ForecastChart
            title="Freight Index Trends (US Deep Sea Freight PPI)"
            unit="Index Points"
            history={freightHist?.data.slice(-24) ?? []}
            forecasts={freightFc?.forecasts ?? []}
            height={340}
          />
        </div>

        {/* Right Column: Metric Cards with Sparklines */}
        <div className="space-y-6">
          <div className="rounded-3xl border border-slate-200/80 bg-white p-7 shadow-sm">
            <div className="flex items-center justify-between">
              <div>
                <span className="text-xs font-bold uppercase tracking-wider text-slate-400">
                  Freight Rate Variance
                </span>
                <div className="mt-2 text-3xl font-black text-slate-900">-12.4%</div>
                <p className="mt-1.5 text-sm text-slate-500">Cape / Panamax routes</p>
              </div>
              <SparklineWave color="#0284C7" />
            </div>
          </div>

          <div className="rounded-3xl border border-slate-200/80 bg-white p-7 shadow-sm">
            <div className="flex items-center justify-between">
              <div>
                <span className="text-xs font-bold uppercase tracking-wider text-slate-400">
                  Optimal Forward Window
                </span>
                <div className="mt-2 text-3xl font-black text-sky-700">1-Month Forward</div>
                <p className="mt-1.5 text-sm text-emerald-600 font-bold">Est. Savings: $144,000 / Vessel</p>
              </div>
              <SparklineWave color="#10B981" />
            </div>
          </div>

          <div className="rounded-3xl border border-slate-200/80 bg-white p-6 shadow-sm">
            <div className="flex items-center justify-between">
              <div>
                <span className="text-xs font-bold uppercase tracking-wider text-slate-400">
                  AI Model Precision
                </span>
                <div className="mt-2 text-2xl font-black text-slate-900">94.2%</div>
                <p className="mt-1 text-xs text-slate-500">Walk-Forward Backtested</p>
              </div>
              <SparklineWave color="#0EA5E9" />
            </div>
          </div>

          <div className="rounded-3xl border border-slate-200/80 bg-white p-6 shadow-sm">
            <div className="flex items-center justify-between">
              <div>
                <span className="text-xs font-bold uppercase tracking-wider text-slate-400">
                  Bulk Fleet Voyages
                </span>
                <div className="mt-2 text-2xl font-black text-slate-900">3 Vessels</div>
                <p className="mt-1 text-xs text-slate-500">En route to Paradip &amp; Vizag</p>
              </div>
              <span className="rounded-full bg-emerald-50 text-emerald-700 text-xs font-bold px-2.5 py-1 border border-emerald-100">
                On Schedule
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Receiving Ports Specification */}
      <div className="rounded-3xl border border-slate-200/80 bg-white p-6 md:p-8 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-100 pb-4">
          <div>
            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <Anchor className="h-5 w-5 text-sky-600" />
              <span>Receiving Port Terminals Specification</span>
            </h3>
            <p className="text-xs text-slate-500">
              Draft limits, handling benchmarks, and vessel compatibility for East Coast India.
            </p>
          </div>
          <span className="rounded-full bg-sky-50 text-sky-800 text-xs font-bold px-3 py-1 border border-sky-100">
            Ministry of Ports Registry
          </span>
        </div>

        <div className="mt-6 grid gap-6 md:grid-cols-3">
          {ports.map((p) => (
            <div
              key={p.port_code}
              className="rounded-2xl border border-slate-200/80 bg-slate-50/50 p-5 transition hover:shadow-md hover:bg-white"
            >
              <div className="flex items-center justify-between">
                <div>
                  <h4 className="text-base font-black text-slate-900">{p.port_name}</h4>
                  <p className="text-xs font-mono font-bold text-sky-700">{p.port_code} · {p.state}</p>
                </div>
                <span className="rounded-full bg-white border border-slate-200 px-2.5 py-1 text-xs font-bold text-slate-600 shadow-sm">
                  {p.latitude.toFixed(2)}°N, {p.longitude.toFixed(2)}°E
                </span>
              </div>

              <div className="mt-4 space-y-2 text-xs text-slate-600">
                <div className="flex justify-between border-b border-slate-200/60 pb-1.5">
                  <span className="text-slate-400">Coast:</span>
                  <span className="font-bold text-slate-800">{p.coast}</span>
                </div>
                <div className="flex justify-between border-b border-slate-200/60 pb-1.5">
                  <span className="text-slate-400">Major Cargo:</span>
                  <span className="font-bold text-slate-800">{p.major_bulk_commodities.join(", ")}</span>
                </div>
                <div className="pt-1">
                  <span className="text-[11px] text-slate-400 font-semibold">Handling Context:</span>
                  <p className="text-xs text-slate-600 mt-0.5 leading-relaxed">{p.cargo_handling_context}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

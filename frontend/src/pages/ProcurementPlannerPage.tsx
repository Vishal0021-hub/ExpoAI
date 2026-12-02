import React, { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Calculator } from "lucide-react";
import { ErrorState, LoadingState } from "../components/StatusViews";
import {
  expoApi,
  type PortInfo,
  type ProcurementCalculateResponse,
} from "../services/api";

export const ProcurementPlannerPage: React.FC = () => {
  const [ports, setPorts] = useState<PortInfo[]>([]);
  const [commodity, setCommodity] = useState("coal_australia");
  const [portCode, setPortCode] = useState("INPRT");
  const [quantity, setQuantity] = useState(75000);
  const [freightRate, setFreightRate] = useState(19.2);
  const [portHandling, setPortHandling] = useState(4.5);
  const [otherCharges, setOtherCharges] = useState(30000);
  const [usdInr, setUsdInr] = useState(84.5);

  // Enterprise details
  const [companyName, setCompanyName] = useState("Tata Steel Kalinganagar");
  const [vesselType, setVesselType] = useState("Panamax (75,000 DWT)");

  const [result, setResult] = useState<ProcurementCalculateResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const calculate = async () => {
    setLoading(true);
    setError(null);
    try {
      const [pts, calc] = await Promise.all([
        ports.length ? Promise.resolve(ports) : expoApi.getPorts(),
        expoApi.calculateProcurement({
          commodity_code: commodity,
          port_code: portCode,
          cargo_quantity_mt: quantity,
          freight_rate_usd_per_mt: freightRate,
          port_handling_usd_per_mt: portHandling,
          other_charges_usd: otherCharges,
          usd_inr_rate: usdInr > 0 ? usdInr : null,
        }),
      ]);
      setPorts(pts);
      setResult(calc);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Calculation failed");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void calculate();
  }, []);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    void calculate();
  };

  const chartData =
    result?.scenarios.map((s) => ({
      name: s.scenario_label,
      Commodity: s.central.commodity_cost_usd,
      Freight: s.central.freight_cost_usd,
      Additional: s.central.additional_costs_usd,
    })) ?? [];

  return (
    <div className="space-y-8">
      {/* Parameter Control Card — Clean Light Theme */}
      <form
        onSubmit={handleSubmit}
        className="rounded-3xl border border-slate-100 bg-white p-7 md:p-9 shadow-sm"
      >
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-5">
          <div>
            <div className="flex items-center gap-2 text-sky-600 text-xs sm:text-sm font-bold uppercase tracking-wider">
              <Calculator className="h-5 w-5" />
              <span>Deterministic Landed-Cost Engine</span>
            </div>
            <h2 className="mt-1.5 text-3xl font-black tracking-tight text-slate-900">
              Vessel Chartering &amp; Cargo Procurement Planner
            </h2>
            <p className="mt-1.5 text-sm text-slate-500">
              Analyze total delivered cost into East Coast India across 0m (Spot), 1m, and 3m forward scenarios.
            </p>
          </div>
          <span className="rounded-full bg-sky-50 text-sky-700 text-xs sm:text-sm font-bold px-4 py-1.5">
            {vesselType} Active
          </span>
        </div>

        <div className="mt-6 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {/* Company Name */}
          <div>
            <label className="block text-xs font-bold uppercase tracking-wider text-slate-600">
              Procuring Organization
            </label>
            <select
              value={companyName}
              onChange={(e) => setCompanyName(e.target.value)}
              className="mt-1.5 w-full rounded-2xl border border-slate-200 bg-slate-50/50 px-4 py-3 text-sm font-bold text-slate-800 focus:border-sky-500 focus:outline-none"
            >
              <option value="Tata Steel Kalinganagar">Tata Steel Kalinganagar</option>
              <option value="SAIL Rourkela">SAIL Rourkela Steel Plant</option>
              <option value="JSW Steel Paradip">JSW Steel Paradip Hub</option>
              <option value="Jindal Steel & Power">Jindal Steel &amp; Power</option>
              <option value="NTPC Simhadri">NTPC Simhadri Power Station</option>
            </select>
          </div>

          {/* Commodity */}
          <div>
            <label className="block text-xs font-bold uppercase tracking-wider text-slate-600">
              Commodity Import
            </label>
            <select
              aria-label="Procurement commodity"
              value={commodity}
              onChange={(e) => setCommodity(e.target.value)}
              className="mt-1.5 w-full rounded-2xl border border-slate-200 bg-slate-50/50 px-4 py-3 text-sm font-bold text-slate-800 focus:border-sky-500 focus:outline-none"
            >
              <option value="coal_australia">Australian Coal (FOB Newcastle)</option>
              <option value="coal_south_africa">South African Coal (FOB Richards Bay)</option>
              <option value="iron_ore">Iron Ore (62% Fe CFR)</option>
            </select>
          </div>

          {/* Receiving Port */}
          <div>
            <label className="block text-xs font-bold uppercase tracking-wider text-slate-600">
              Receiving Port (East Coast)
            </label>
            <select
              aria-label="Receiving port"
              value={portCode}
              onChange={(e) => {
                setPortCode(e.target.value);
                if (e.target.value === "INPRT") setPortHandling(4.5);
                if (e.target.value === "INVTZ") setPortHandling(5.2);
                if (e.target.value === "INMAA") setPortHandling(4.8);
              }}
              className="mt-1.5 w-full rounded-2xl border border-slate-200 bg-slate-50/50 px-4 py-3 text-sm font-bold text-slate-800 focus:border-sky-500 focus:outline-none"
            >
              <option value="INPRT">Paradip Port (INPRT · Odisha)</option>
              <option value="INVTZ">Visakhapatnam Port (INVTZ · Andhra Pradesh)</option>
              <option value="INMAA">Chennai Port (INMAA · Tamil Nadu)</option>
            </select>
          </div>

          {/* Vessel Cargo Quantity */}
          <div>
            <label className="block text-xs font-bold uppercase tracking-wider text-slate-600">
              Cargo Parcel Size (MT)
            </label>
            <input
              type="number"
              min={5000}
              step={5000}
              value={quantity}
              onChange={(e) => {
                const qty = Number(e.target.value);
                setQuantity(qty);
                if (qty >= 150000) setVesselType("Capesize (180,000 DWT)");
                else if (qty >= 70000) setVesselType("Panamax (75,000 DWT)");
                else setVesselType("Supramax (55,000 DWT)");
              }}
              className="mt-1.5 w-full rounded-2xl border border-slate-200 bg-slate-50/50 px-4 py-3 text-sm font-bold text-slate-800 focus:border-sky-500 focus:outline-none"
            />
          </div>

          {/* Freight Rate */}
          <div>
            <label className="block text-xs font-bold uppercase tracking-wider text-slate-600">
              Ocean Freight ($/MT)
            </label>
            <input
              type="number"
              step={0.1}
              value={freightRate}
              onChange={(e) => setFreightRate(Number(e.target.value))}
              className="mt-1.5 w-full rounded-2xl border border-slate-200 bg-slate-50/50 px-4 py-3 text-sm font-bold text-slate-800 focus:border-sky-500 focus:outline-none"
            />
          </div>

          {/* Port Handling */}
          <div>
            <label className="block text-xs font-bold uppercase tracking-wider text-slate-600">
              Discharge Handling ($/MT)
            </label>
            <input
              type="number"
              step={0.1}
              value={portHandling}
              onChange={(e) => setPortHandling(Number(e.target.value))}
              className="mt-1.5 w-full rounded-2xl border border-slate-200 bg-slate-50/50 px-4 py-3 text-sm font-bold text-slate-800 focus:border-sky-500 focus:outline-none"
            />
          </div>

          {/* Other Port & Insurance Charges */}
          <div>
            <label className="block text-xs font-bold uppercase tracking-wider text-slate-600">
              Other Dues &amp; Insurance ($)
            </label>
            <input
              type="number"
              step={1000}
              value={otherCharges}
              onChange={(e) => setOtherCharges(Number(e.target.value))}
              className="mt-1.5 w-full rounded-2xl border border-slate-200 bg-slate-50/50 px-3.5 py-2.5 text-xs font-bold text-slate-800 focus:border-sky-500 focus:outline-none"
            />
          </div>

          {/* USD / INR Exchange Rate */}
          <div>
            <label className="block text-xs font-bold uppercase tracking-wider text-slate-600">
              USD/INR FX Rate
            </label>
            <input
              type="number"
              step={0.1}
              value={usdInr}
              onChange={(e) => setUsdInr(Number(e.target.value))}
              className="mt-1.5 w-full rounded-2xl border border-slate-200 bg-slate-50/50 px-3.5 py-2.5 text-xs font-bold text-slate-800 focus:border-sky-500 focus:outline-none"
            />
          </div>

          {/* Submit Button */}
          <div className="flex items-end">
            <button
              type="submit"
              className="w-full rounded-2xl bg-sky-600 px-5 py-3 text-xs font-black uppercase tracking-wider text-white shadow-md shadow-sky-500/20 hover:bg-sky-700 transition"
            >
              Compute Landed Cost
            </button>
          </div>
        </div>
      </form>

      {loading && <LoadingState label="Computing landed cost scenarios & sensitivity envelopes..." />}
      {error && <ErrorState message={error} onRetry={calculate} />}

      {!loading && !error && result && (
        <>
          {/* Charts & Insights */}
          <div className="grid gap-6 lg:grid-cols-2">
            <div className="rounded-3xl border border-slate-100 bg-white p-6 shadow-sm">
              <h3 className="mb-4 text-base font-bold text-slate-900 border-b border-slate-100 pb-3">
                Total Landed Cost Breakdown by Forward Scenario (USD)
              </h3>
              <div className="h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#F1F5F9" vertical={false} />
                    <XAxis dataKey="name" stroke="#94A3B8" tick={{ fill: "#64748B", fontSize: 11 }} axisLine={false} tickLine={false} />
                    <YAxis stroke="#94A3B8" tick={{ fill: "#64748B", fontSize: 11 }} axisLine={false} tickLine={false} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "#FFFFFF",
                        borderColor: "#E2E8F0",
                        borderRadius: "1rem",
                        color: "#0F172A",
                        fontSize: "12px",
                      }}
                    />
                    <Legend />
                    <Bar dataKey="Commodity" stackId="a" fill="#0284C7" radius={[0, 0, 0, 0]} />
                    <Bar dataKey="Freight" stackId="a" fill="#38BDF8" radius={[0, 0, 0, 0]} />
                    <Bar dataKey="Additional" stackId="a" fill="#CBD5E1" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="rounded-3xl border border-slate-100 bg-white p-6 shadow-sm">
              <h3 className="mb-4 text-base font-bold text-slate-900 border-b border-slate-100 pb-3">
                Explainable Decision Insights &amp; Sensitivity Analysis
              </h3>
              <div className="space-y-3">
                {result.decision_insights.map((ins, i) => (
                  <div
                    key={i}
                    className="rounded-2xl border border-slate-100 bg-slate-50/70 p-4 text-xs font-medium text-slate-700 leading-relaxed"
                  >
                    {ins}
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Scenario Comparison Table */}
          <div className="overflow-hidden rounded-3xl border border-slate-100 bg-white shadow-sm">
            <div className="border-b border-slate-100 bg-slate-50/60 px-6 py-4 flex items-center justify-between">
              <h3 className="text-sm font-bold uppercase tracking-wider text-slate-800">
                Forward Procurement Scenarios Matrix ({companyName})
              </h3>
              <span className="text-xs font-semibold text-sky-700 bg-sky-50 px-3 py-1 rounded-full border border-sky-100">
                Deterministic Model Mathematics
              </span>
            </div>
            <div className="overflow-x-auto">
              <table className="min-w-full text-left text-sm">
                <thead className="bg-slate-50 text-xs font-bold uppercase tracking-wider text-slate-500 border-b border-slate-100">
                  <tr>
                    <th className="px-6 py-3.5">Scenario Window</th>
                    <th className="px-6 py-3.5">Target Date</th>
                    <th className="px-6 py-3.5">Commodity ($/MT)</th>
                    <th className="px-6 py-3.5">Total Landed Cost (USD)</th>
                    <th className="px-6 py-3.5">Total Landed Cost (INR)</th>
                    <th className="px-6 py-3.5">Net Delta vs. Now</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 bg-white">
                  {result.scenarios.map((s) => (
                    <tr key={s.horizon_months} className="hover:bg-slate-50/80 transition">
                      <td className="px-6 py-3.5 font-bold text-slate-900">{s.scenario_label}</td>
                      <td className="px-6 py-3.5 text-slate-500 font-mono">{s.target_date}</td>
                      <td className="px-6 py-3.5 text-sky-700 font-bold font-mono">
                        ${s.central.commodity_price_usd_per_mt.toFixed(2)}
                      </td>
                      <td className="px-6 py-3.5 text-base font-black text-slate-900">
                        ${s.central.total_landed_cost_usd.toLocaleString()}
                      </td>
                      <td className="px-6 py-3.5 text-slate-600 font-mono">
                        {s.central.total_landed_cost_inr
                          ? `₹${s.central.total_landed_cost_inr.toLocaleString()}`
                          : "—"}
                      </td>
                      <td className="px-6 py-3.5">
                        <span
                          className={`font-black text-xs px-2.5 py-1 rounded-full ${s.delta_vs_now_usd < 0
                            ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                            : s.delta_vs_now_usd > 0
                              ? "bg-rose-50 text-rose-700 border border-rose-200"
                              : "bg-slate-100 text-slate-600"
                            }`}
                        >
                          {s.delta_vs_now_usd < 0
                            ? `Save $${Math.abs(s.delta_vs_now_usd).toLocaleString()} (${s.delta_vs_now_pct.toFixed(1)}%)`
                            : s.delta_vs_now_usd > 0
                              ? `+$${s.delta_vs_now_usd.toLocaleString()} (+${s.delta_vs_now_pct.toFixed(1)}%)`
                              : "Baseline"}
                        </span>
                      </td>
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

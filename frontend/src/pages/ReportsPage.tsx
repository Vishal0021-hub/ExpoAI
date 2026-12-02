import React, { useEffect, useState } from "react";
import { MapPin, Database, ShieldCheck } from "lucide-react";
import { ErrorState, LoadingState } from "../components/StatusViews";
import { expoApi, type PortInfo } from "../services/api";

export const ReportsPage: React.FC = () => {
  const [ports, setPorts] = useState<PortInfo[]>([]);
  const [runs, setRuns] = useState<
    Array<{
      run_id: number;
      target_type: string;
      target_key: string;
      model_name: string;
      train_cutoff_date: string;
      created_at: string;
    }>
  >([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      const [pts, rns] = await Promise.all([
        expoApi.getPorts(),
        expoApi.getForecastResults(10),
      ]);
      setPorts(pts);
      setRuns(rns);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load reports");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, []);

  if (loading) return <LoadingState label="Loading port registry and audit log..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;

  return (
    <div className="space-y-8">
      {/* East Coast Port Registry Card — Clean Light Theme */}
      <div className="overflow-hidden rounded-3xl border border-slate-100 bg-white shadow-sm">
        <div className="border-b border-slate-100 bg-slate-50/60 px-7 py-5 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <MapPin className="h-5 w-5 text-sky-600" />
            <h2 className="text-lg font-bold text-slate-900">
              East Coast India Port Authority Registry (shipmin.gov.in)
            </h2>
          </div>
          <span className="text-xs sm:text-sm text-slate-500 font-semibold">Official Ministry Data</span>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full text-left text-base">
            <thead className="bg-slate-50 text-xs sm:text-sm font-bold uppercase tracking-wider text-slate-500 border-b border-slate-100">
              <tr>
                <th className="px-7 py-4">UN/LOCODE</th>
                <th className="px-7 py-4">Port Authority Name</th>
                <th className="px-7 py-4">Maritime State</th>
                <th className="px-7 py-4">Bulk Commodities</th>
                <th className="px-7 py-4">Discharge Berth Context</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 bg-white">
              {ports.map((p) => (
                <tr key={p.port_code} className="hover:bg-slate-50/80 transition">
                  <td className="px-7 py-4 font-mono text-sm font-bold text-sky-700">{p.port_code}</td>
                  <td className="px-7 py-4 font-bold text-slate-900">{p.port_name}</td>
                  <td className="px-7 py-4 text-slate-600">{p.state}</td>
                  <td className="px-7 py-4 text-slate-800 font-medium">{p.major_bulk_commodities.join(", ")}</td>
                  <td className="px-7 py-4 text-sm text-slate-500 max-w-lg">{p.cargo_handling_context}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Model Audit Log Card */}
      <div className="overflow-hidden rounded-3xl border border-slate-100 bg-white shadow-sm">
        <div className="border-b border-slate-100 bg-slate-50/60 px-7 py-5 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <Database className="h-5 w-5 text-sky-600" />
            <h2 className="text-lg font-bold text-slate-900">
              Model Training &amp; Forecast Audit Log
            </h2>
          </div>
          <span className="text-xs sm:text-sm text-emerald-700 bg-emerald-50 border border-emerald-200 px-3 py-1 rounded-full font-semibold flex items-center gap-1.5">
            <ShieldCheck className="h-4 w-4" /> Persisted In Database
          </span>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full text-left text-base">
            <thead className="bg-slate-50 text-xs sm:text-sm font-bold uppercase tracking-wider text-slate-500 border-b border-slate-100">
              <tr>
                <th className="px-6 py-3.5">Run ID</th>
                <th className="px-6 py-3.5">Target Key</th>
                <th className="px-6 py-3.5">Algorithm</th>
                <th className="px-6 py-3.5">Training Cutoff Date</th>
                <th className="px-6 py-3.5">Timestamp (UTC)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 bg-white">
              {runs.map((r) => (
                <tr key={r.run_id} className="hover:bg-slate-50/80 transition">
                  <td className="px-6 py-3.5 font-mono font-bold text-sky-700">#{r.run_id}</td>
                  <td className="px-6 py-3.5 font-bold text-slate-900 uppercase">{r.target_key}</td>
                  <td className="px-6 py-3.5 text-slate-800 font-mono uppercase font-bold">{r.model_name}</td>
                  <td className="px-6 py-3.5 text-slate-600 font-mono">{r.train_cutoff_date}</td>
                  <td className="px-6 py-3.5 text-xs text-slate-400 font-mono">{r.created_at}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

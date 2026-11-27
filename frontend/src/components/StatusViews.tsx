import React from "react";

export const LoadingState: React.FC<{ label?: string }> = ({
  label = "Processing real-time forecasts & database queries...",
}) => (
  <div
    className="flex items-center justify-center rounded-3xl border border-slate-100 bg-white p-12 text-sm font-medium text-slate-700 shadow-sm"
    role="status"
  >
    <span className="mr-3 h-5 w-5 animate-spin rounded-full border-2 border-slate-200 border-t-sky-600" />
    <span className="text-base text-sky-700 font-bold">{label}</span>
  </div>
);

export const ErrorState: React.FC<{ message: string; onRetry?: () => void }> = ({
  message,
  onRetry,
}) => (
  <div
    className="rounded-3xl border border-rose-100 bg-rose-50/50 p-6 text-sm text-rose-800 shadow-sm"
    role="alert"
  >
    <p className="text-base font-bold text-rose-900">Encountered an Issue</p>
    <p className="mt-1 text-sm text-rose-700">{message}</p>
    {onRetry && (
      <button
        type="button"
        onClick={onRetry}
        className="mt-4 rounded-xl bg-rose-600 hover:bg-rose-700 px-4 py-2 text-xs font-bold text-white shadow-sm transition"
      >
        Retry Query
      </button>
    )}
  </div>
);

export const EmptyState: React.FC<{ title: string; subtitle?: string }> = ({
  title,
  subtitle,
}) => (
  <div className="rounded-3xl border border-dashed border-slate-200 bg-white p-12 text-center shadow-sm">
    <p className="text-base font-bold text-slate-800">{title}</p>
    {subtitle && <p className="mt-1.5 text-xs text-slate-500">{subtitle}</p>}
  </div>
);

export const KpiCard: React.FC<{
  title: string;
  value: string;
  subtitle?: string;
  badge?: string;
  trend?: string;
  icon?: React.ReactNode;
}> = ({ title, value, subtitle, badge, trend, icon }) => (
  <div className="relative overflow-hidden rounded-3xl border border-slate-100 bg-white p-6 shadow-sm transition-all duration-200 hover:shadow-md group">
    <div className="flex items-center justify-between">
      <div className="flex items-center gap-2">
        {icon && <div className="text-sky-600">{icon}</div>}
        <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
          {title}
        </span>
      </div>
      {badge && (
        <span className="rounded-full bg-sky-50 border border-sky-100 px-2.5 py-0.5 text-[11px] font-bold text-sky-700">
          {badge}
        </span>
      )}
    </div>

    <div className="mt-4 flex items-baseline justify-between">
      <div className="text-2xl font-black tracking-tight text-slate-900">{value}</div>
      {trend && (
        <span className="text-xs font-bold text-emerald-600 bg-emerald-50 border border-emerald-100 px-2 py-0.5 rounded-full">
          {trend}
        </span>
      )}
    </div>

    {subtitle && <p className="mt-2 text-xs text-slate-500">{subtitle}</p>}
  </div>
);

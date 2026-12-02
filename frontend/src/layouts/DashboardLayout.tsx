import React, { useRef, useState, useEffect } from "react";
import { NavLink, Outlet } from "react-router-dom";
import {
  Anchor,
  BarChart3,
  Calculator,
  Compass,
  FileText,
  Gauge,
  LineChart,
  LogOut,
  Ship,
  User,
  ChevronDown,
  ShieldCheck,
  Bell,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { AuthModal } from "../components/AuthModal";

const NAV_ITEMS = [
  { to: "/", label: "Overview", icon: Gauge },
  { to: "/procurement", label: "Procurement Planner", icon: Calculator },
  { to: "/forecasting", label: "AI Forecast Lab", icon: BarChart3 },
  { to: "/models", label: "Model Metrics", icon: Anchor },
  { to: "/freight", label: "Freight Trends", icon: Ship },
  { to: "/commodities", label: "Commodities", icon: LineChart },
  { to: "/reports", label: "Ports & Audit", icon: FileText },
];

export const DashboardLayout: React.FC = () => {
  const { user, logout } = useAuth();
  const [profileOpen, setProfileOpen] = useState(false);
  const [loginModalOpen, setLoginModalOpen] = useState(false);
  const profileRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (profileRef.current && !profileRef.current.contains(e.target as Node)) {
        setProfileOpen(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  return (
    <div className="min-h-screen bg-[#F0F4F8] text-slate-800 font-sans antialiased">
      {/* Top Maritime Navigation Bar — Ocean Blue & Ship Charcoal Styling */}
      <header className="sticky top-0 z-40 bg-[#0B192C] text-white shadow-lg border-b border-sky-900/40">
        <div className="mx-auto flex w-full max-w-[1920px] items-center justify-between px-4 sm:px-8 xl:px-12 2xl:px-16 py-4">
          {/* Brand Logo & Title */}
          <div className="flex items-center gap-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-tr from-sky-500 to-blue-600 shadow-md shadow-sky-500/30 text-white">
              <Compass className="h-7 w-7 animate-spin-slow" />
            </div>
            <div>
              <div className="flex items-center gap-2.5">
                <span className="text-2xl sm:text-3xl font-black tracking-tight text-white">
                  ExpoAI
                </span>
                <span className="rounded-md bg-sky-500/20 border border-sky-400/30 px-2.5 py-0.5 text-[11px] font-bold tracking-wider uppercase text-sky-300">
                  MARITIME
                </span>
              </div>
              <p className="text-xs sm:text-sm font-medium text-slate-300 hidden md:block">
                East Coast India Bulk Procurement &amp; Freight Optimization
              </p>
            </div>
          </div>

          {/* Right Section: Port Status, Notifications & Profile Avatar */}
          <div className="flex items-center gap-4 sm:gap-5">
            <div className="hidden lg:flex items-center gap-2.5 rounded-xl border border-sky-700/50 bg-[#1E3E62]/60 px-4 py-2 text-xs sm:text-sm text-sky-200">
              <span className="h-2.5 w-2.5 rounded-full bg-emerald-400 animate-pulse" />
              <span>Target Ports: <strong>Paradip · Vizag · Chennai</strong></span>
            </div>

            <button
              type="button"
              className="p-2.5 text-slate-300 hover:text-white hover:bg-slate-800 rounded-xl transition"
              title="Notifications"
            >
              <div className="relative">
                <Bell className="h-5 w-5" />
                <span className="absolute -top-0.5 -right-0.5 h-2 w-2 rounded-full bg-red-500" />
              </div>
            </button>

            {/* Circular Profile Avatar / Dropdown */}
            <div className="relative" ref={profileRef}>
              {user ? (
                <button
                  type="button"
                  onClick={() => setProfileOpen(!profileOpen)}
                  className="flex items-center gap-3 rounded-full border border-sky-600/40 bg-[#1E3E62] p-1.5 pr-4 hover:bg-sky-900 transition shadow-sm group"
                >
                  <div className="flex h-10 w-10 items-center justify-center rounded-full bg-gradient-to-tr from-sky-400 to-blue-600 text-base font-black text-white shadow-inner">
                    {user.full_name.charAt(0)}
                  </div>
                  <div className="text-left hidden sm:block">
                    <p className="text-sm font-bold text-white group-hover:text-sky-200 leading-tight">
                      {user.full_name.split(" ")[0]}
                    </p>
                    <p className="text-[11px] text-sky-300 font-semibold leading-tight">
                      {user.role}
                    </p>
                  </div>
                  <ChevronDown className="h-4 w-4 text-slate-300 group-hover:text-white transition" />
                </button>
              ) : (
                <button
                  type="button"
                  onClick={() => setLoginModalOpen(true)}
                  className="rounded-xl bg-sky-600 px-5 py-2.5 text-sm font-bold text-white shadow-md shadow-sky-600/30 hover:bg-sky-500 transition"
                >
                  Sign In / Sign Up
                </button>
              )}

              {/* Profile Dropdown Menu */}
              {profileOpen && user && (
                <div className="absolute right-0 mt-2 w-72 rounded-2xl border border-slate-700 bg-[#0B192C] p-4 shadow-2xl z-50 animate-in fade-in slide-in-from-top-2 duration-150 text-white">
                  <div className="flex items-center gap-3 border-b border-slate-700 pb-3">
                    <div className="flex h-11 w-11 items-center justify-center rounded-full bg-sky-500 text-base font-black text-white shadow-sm">
                      {user.full_name.charAt(0)}
                    </div>
                    <div>
                      <h4 className="text-sm font-bold text-white">{user.full_name}</h4>
                      <p className="text-xs text-slate-400 font-mono">{user.email}</p>
                    </div>
                  </div>

                  <div className="py-2.5 text-xs text-slate-300 space-y-1.5 border-b border-slate-700">
                    <div className="flex justify-between">
                      <span className="text-slate-400">Org:</span>
                      <strong className="text-white">{user.organization}</strong>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-slate-400">Database:</span>
                      <span className="inline-flex items-center gap-1 text-[11px] font-bold text-emerald-400">
                        <ShieldCheck className="h-3 w-3" /> Connected
                      </span>
                    </div>
                  </div>

                  <div className="pt-2 space-y-1">
                    <button
                      type="button"
                      onClick={() => {
                        setProfileOpen(false);
                        setLoginModalOpen(true);
                      }}
                      className="w-full flex items-center gap-2 rounded-xl px-3 py-2 text-xs font-semibold text-slate-200 hover:bg-slate-800 transition"
                    >
                      <User className="h-3.5 w-3.5 text-sky-400" />
                      <span>Switch Account / Re-login</span>
                    </button>

                    <button
                      type="button"
                      onClick={() => {
                        logout();
                        setProfileOpen(false);
                      }}
                      className="w-full flex items-center gap-2 rounded-xl px-3 py-2 text-xs font-semibold text-rose-400 hover:bg-rose-950/40 transition"
                    >
                      <LogOut className="h-3.5 w-3.5" />
                      <span>Sign Out</span>
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Navigation Tabs Bar — Spacious, Ocean Blue Accents */}
        <div className="bg-[#1E3E62] px-4 sm:px-8 xl:px-12 2xl:px-16 py-2.5 border-t border-sky-800/40">
          <div className="mx-auto flex w-full max-w-[1920px] items-center gap-2 sm:gap-3 overflow-x-auto">
            {NAV_ITEMS.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                className={({ isActive }) =>
                  `flex items-center gap-2.5 rounded-xl px-4 sm:px-5 py-2.5 text-xs sm:text-sm font-bold transition-all duration-150 whitespace-nowrap ${
                    isActive
                      ? "bg-sky-500 text-white shadow-md shadow-sky-500/25"
                      : "text-slate-300 hover:text-white hover:bg-sky-800/50"
                  }`
                }
              >
                <item.icon className="h-4 w-4" />
                <span>{item.label}</span>
              </NavLink>
            ))}
          </div>
        </div>
      </header>

      {/* Main Content View with full-screen width & generous padding */}
      <main className="mx-auto w-full max-w-[1920px] px-4 sm:px-8 xl:px-12 2xl:px-16 py-8 sm:py-10">
        <Outlet />
      </main>

      {/* Login & Register Modal */}
      <AuthModal isOpen={loginModalOpen} onClose={() => setLoginModalOpen(false)} />
    </div>
  );
};

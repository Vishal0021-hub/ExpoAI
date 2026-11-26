"""Phase 2 Exploratory Data Analysis (EDA) and visualization generator."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from statsmodels.tsa.seasonal import seasonal_decompose


def _save_line_plot(
    df: pd.DataFrame,
    cols: list[tuple[str, str]],
    title: str,
    ylabel: str,
    out_path: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for col, label in cols:
        sub = df.dropna(subset=[col])
        ax.plot(sub["date"], sub[col], label=label, linewidth=1.4)
    ax.set_title(title)
    ax.set_xlabel("Date")
    ax.set_ylabel(ylabel)
    ax.grid(True, alpha=0.3)
    if len(cols) > 1:
        ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def run_eda(project_root: Path) -> dict[str, Any]:
    """Generate EDA statistics, seasonal decomposition checks, and charts."""
    proc_dir = project_root / "data" / "processed"
    out_dir = project_root / "ml" / "eda" / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(proc_dir / "monthly_market_data.csv", parse_dates=["date"])
    df = df.sort_values("date").reset_index(drop=True)

    # 1. Historical trend plots
    _save_line_plot(
        df,
        [("coal_australia", "Coal, Australian ($/mt)"), ("coal_south_africa", "Coal, South African ($/mt)")],
        "Historical Coal Prices (Monthly, World Bank Pink Sheet)",
        "USD per Metric Tonne ($/mt)",
        out_dir / "coal_historical_prices.png",
    )
    _save_line_plot(
        df,
        [("iron_ore", "Iron ore, cfr spot ($/dmtu)")],
        "Historical Iron Ore Prices (Monthly, World Bank Pink Sheet)",
        "USD per Dry Metric Tonne Unit ($/dmtu)",
        out_dir / "iron_ore_historical_prices.png",
    )
    _save_line_plot(
        df,
        [("freight_proxy", "Freight Index Proxy (US Deep Sea Freight PPI)")],
        "Freight Index Proxy (US Deep Sea Freight PPI, Monthly)",
        "Index (Jun 1988 = 100)",
        out_dir / "freight_proxy_trends.png",
    )
    _save_line_plot(
        df,
        [("crude_oil_brent", "Crude oil, Brent ($/bbl)")],
        "Historical Brent Crude Oil Prices (Monthly, World Bank Pink Sheet)",
        "USD per Barrel ($/bbl)",
        out_dir / "brent_crude_trends.png",
    )

    # 2. Correlation heatmap (overlapping period where all series are non-null)
    corr_cols = ["coal_australia", "coal_south_africa", "iron_ore", "crude_oil_brent", "freight_proxy"]
    corr_df = df[corr_cols].dropna().corr()

    fig, ax = plt.subplots(figsize=(7, 5.5))
    im = ax.imshow(corr_df.values, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr_cols)))
    ax.set_yticks(range(len(corr_cols)))
    ax.set_xticklabels(["Coal AU", "Coal ZA", "Iron Ore", "Brent", "Freight Proxy"], rotation=30, ha="right")
    ax.set_yticklabels(["Coal AU", "Coal ZA", "Iron Ore", "Brent", "Freight Proxy"])
    for i in range(len(corr_cols)):
        for j in range(len(corr_cols)):
            ax.text(j, i, f"{corr_df.values[i, j]:.2f}", ha="center", va="center", color="black", fontsize=9)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    ax.set_title("Cross-Series Pearson Correlation (Overlapping Monthly Sample)")
    fig.tight_layout()
    fig.savefig(out_dir / "correlation_heatmap.png", dpi=150)
    plt.close(fig)

    # 3. Monthly seasonality & annual trend analysis (Coal Australia & Freight Proxy)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month

    annual_coal = df.dropna(subset=["coal_australia"]).groupby("year")["coal_australia"].mean()
    annual_freight = df.dropna(subset=["freight_proxy"]).groupby("year")["freight_proxy"].mean()
    axes[0].plot(annual_coal.index, annual_coal.values, label="Coal AU ($/mt)")
    axes[0].set_title("Annual Average: Coal Australia")
    axes[0].set_xlabel("Year")
    axes[0].set_ylabel("$/mt")
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(annual_freight.index, annual_freight.values, color="tab:orange", label="Freight Proxy")
    axes[1].set_title("Annual Average: Freight Index Proxy (US Deep Sea Freight PPI)")
    axes[1].set_xlabel("Year")
    axes[1].set_ylabel("Index (Jun 1988 = 100)")
    axes[1].grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_dir / "monthly_annual_trends.png", dpi=150)
    plt.close(fig)

    # 4. Seasonal decomposition strength summary (last 10 years = 120 months)
    seasonality_summary: dict[str, Any] = {}
    for col in ["coal_australia", "freight_proxy"]:
        sub = df[["date", col]].dropna().tail(120).set_index("date")[col]
        decomp = seasonal_decompose(sub, model="additive", period=12)
        resid_var = float(np.nanvar(decomp.resid))
        seasonal_var = float(np.nanvar(decomp.seasonal))
        seasonality_summary[col] = {
            "window_months": int(len(sub)),
            "seasonal_std": round(float(np.nanstd(decomp.seasonal)), 4),
            "residual_std": round(float(np.nanstd(decomp.resid)), 4),
            "seasonal_to_resid_var_ratio": round(seasonal_var / resid_var, 4) if resid_var > 0 else None,
        }

    eda_summary = {
        "correlation_matrix": corr_df.round(4).to_dict(),
        "seasonality_10y": seasonality_summary,
        "notes": [
            "USD/INR from FRED is deferred until FRED_API_KEY is configured.",
            "Freight series is Freight Index Proxy (US Deep Sea Freight PPI), not BDI.",
        ],
        "charts_generated": [
            "coal_historical_prices.png",
            "iron_ore_historical_prices.png",
            "freight_proxy_trends.png",
            "brent_crude_trends.png",
            "correlation_heatmap.png",
            "monthly_annual_trends.png",
        ],
    }
    (out_dir / "eda_summary.json").write_text(json.dumps(eda_summary, indent=2), encoding="utf-8")
    return eda_summary


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    res = run_eda(root)
    print(f"[EDA] Generated {len(res['charts_generated'])} charts in ml/eda/outputs/")

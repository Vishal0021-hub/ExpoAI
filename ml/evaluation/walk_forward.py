"""Walk-forward (rolling-origin) evaluation for Freight and Commodity models.

Evaluates Naive, ARIMA, SARIMA, and Prophet across horizons 1, 3, and 6 months
using MAE, RMSE, and guarded MAPE, and compares every model against Naive.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from ml.forecasting.base import (
    HORIZONS,
    SUPPORTED_MODELS,
    fit_model,
    load_monthly_series,
    predict_horizons,
)


def compute_mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(np.mean(np.abs(y_true - y_pred)))


def compute_rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(np.sqrt(np.mean((y_true - y_pred) ** 2)))


def compute_mape(y_true: np.ndarray, y_pred: np.ndarray, eps: float = 1e-6) -> float | None:
    """Compute MAPE (%) only when all actuals are strictly away from zero."""
    if np.any(np.abs(y_true) <= eps):
        return None
    return float(np.mean(np.abs((y_true - y_pred) / y_true)) * 100.0)


def evaluate_target_walk_forward(
    target_key: str,
    target_label: str,
    unit: str,
    processed_csv: Path,
    eval_window_months: int = 18,
    max_horizon: int = 6,
    models: tuple[str, ...] = SUPPORTED_MODELS,
) -> dict[str, Any]:
    """Run rolling-origin walk-forward evaluation for one target series."""
    df = load_monthly_series(processed_csv)
    if len(df) < eval_window_months + 36:
        raise ValueError(f"Series {target_key} too short for walk-forward evaluation.")

    first_eval_idx = len(df) - eval_window_months
    last_origin_idx = len(df) - max_horizon
    origin_indices = list(range(first_eval_idx, last_origin_idx + 1))

    # Collect predictions per model and horizon
    records: dict[str, list[dict[str, Any]]] = {m: [] for m in models}
    for origin_idx in origin_indices:
        train_slice = df.iloc[:origin_idx].copy().reset_index(drop=True)
        actual_slice = df.iloc[origin_idx : origin_idx + max_horizon].copy().reset_index(drop=True)

        for model_name in models:
            artifact, _ = fit_model(train_slice, model_name=model_name)
            preds = predict_horizons(artifact, max_horizon=max_horizon)
            for pt, actual_row in zip(preds, actual_slice.itertuples(index=False)):
                records[model_name].append(
                    {
                        "origin_date": str(pd.Timestamp(train_slice["date"].iloc[-1]).date()),
                        "forecast_date": pt.forecast_date,
                        "actual_date": str(pd.Timestamp(actual_row.date).date()),
                        "horizon": pt.horizon_month,
                        "actual": float(actual_row.value),
                        "predicted": float(pt.predicted_value),
                    }
                )

    model_metrics: dict[str, Any] = {}
    for model_name in models:
        mdf = pd.DataFrame(records[model_name])
        y_true_all = mdf["actual"].to_numpy()
        y_pred_all = mdf["predicted"].to_numpy()
        abs_err_all = np.abs(y_true_all - y_pred_all)

        horizon_metrics: dict[str, Any] = {}
        for h in HORIZONS:
            hdf = mdf[mdf["horizon"] == h]
            yt = hdf["actual"].to_numpy()
            yp = hdf["predicted"].to_numpy()
            mape_h = compute_mape(yt, yp)
            horizon_metrics[f"{h}m"] = {
                "mae": round(compute_mae(yt, yp), 4),
                "rmse": round(compute_rmse(yt, yp), 4),
                "mape_pct": round(mape_h, 4) if mape_h is not None else None,
                "n_origins": int(len(hdf)),
            }

        mape_all = compute_mape(y_true_all, y_pred_all)
        model_metrics[model_name] = {
            "overall": {
                "mae": round(compute_mae(y_true_all, y_pred_all), 4),
                "rmse": round(compute_rmse(y_true_all, y_pred_all), 4),
                "mape_pct": round(mape_all, 4) if mape_all is not None else None,
                "error_std": round(float(np.std(abs_err_all, ddof=1)), 4),
                "n_predictions": int(len(mdf)),
            },
            "by_horizon": horizon_metrics,
        }

    naive_rmse = model_metrics["naive"]["overall"]["rmse"]
    naive_mae = model_metrics["naive"]["overall"]["mae"]
    for model_name, mdata in model_metrics.items():
        m_rmse = mdata["overall"]["rmse"]
        m_mae = mdata["overall"]["mae"]
        mdata["beats_naive_rmse"] = bool(m_rmse < naive_rmse)
        mdata["beats_naive_mae"] = bool(m_mae < naive_mae)
        mdata["rmse_vs_naive_pct"] = round(((m_rmse - naive_rmse) / naive_rmse) * 100.0, 2)

    # Select best model by lowest overall RMSE
    best_model = min(models, key=lambda m: model_metrics[m]["overall"]["rmse"])

    return {
        "target_key": target_key,
        "target_label": target_label,
        "unit": unit,
        "rolling_origins": len(origin_indices),
        "first_origin_date": str(pd.Timestamp(df["date"].iloc[origin_indices[0] - 1]).date()),
        "last_origin_date": str(pd.Timestamp(df["date"].iloc[origin_indices[-1] - 1]).date()),
        "selected_model": best_model,
        "selected_beats_naive": model_metrics[best_model]["beats_naive_rmse"],
        "models": model_metrics,
    }


def _render_markdown_report(results: dict[str, Any]) -> str:
    lines = [
        "# Model Evaluation Report (Walk-Forward Validation)",
        "",
        f"Generated: {results['generated_at_utc']}",
        "",
        "Each target is evaluated independently using rolling-origin walk-forward validation across 1, 3, and 6-month horizons.",
        "Every candidate model is benchmarked directly against the **Naive** baseline.",
        "",
    ]
    for target_key, tdata in results["targets"].items():
        lines.extend(
            [
                f"## {tdata['target_label']} (`{target_key}`, {tdata['unit']})",
                f"- **Rolling Origins:** {tdata['rolling_origins']} (`{tdata['first_origin_date']}` to `{tdata['last_origin_date']}`)",
                f"- **Selected Model (Lowest Overall RMSE):** `{tdata['selected_model']}` (Beats Naive RMSE: **{tdata['selected_beats_naive']}**)",
                "",
                "| Model | Overall MAE | Overall RMSE | Overall MAPE (%) | Error Std | 1m RMSE | 3m RMSE | 6m RMSE | vs Naive RMSE |",
                "|---|---|---|---|---|---|---|---|---|",
            ]
        )
        for mname, mdata in tdata["models"].items():
            ov = mdata["overall"]
            bh = mdata["by_horizon"]
            vs_naive = "Baseline" if mname == "naive" else f"{mdata['rmse_vs_naive_pct']:+.2f}%"
            mape_str = f"{ov['mape_pct']:.2f}%" if ov["mape_pct"] is not None else "N/A"
            lines.append(
                f"| `{mname}` | {ov['mae']:.4f} | {ov['rmse']:.4f} | {mape_str} | "
                f"{ov['error_std']:.4f} | {bh['1m']['rmse']:.4f} | {bh['3m']['rmse']:.4f} | "
                f"{bh['6m']['rmse']:.4f} | {vs_naive} |"
            )
        lines.append("")
    return "\n".join(lines)


def run_evaluation(project_root: Path) -> dict[str, Any]:
    """Evaluate Freight Proxy and Coal Australia models and write reports."""
    proc_dir = project_root / "data" / "processed"
    eval_dir = project_root / "ml" / "evaluation"
    docs_dir = project_root / "docs"
    eval_dir.mkdir(parents=True, exist_ok=True)
    docs_dir.mkdir(parents=True, exist_ok=True)

    targets_cfg = [
        (
            "freight_proxy",
            "Freight Index Proxy (US Deep Sea Freight PPI)",
            "Index (Jun 1988 = 100)",
            proc_dir / "freight_proxy_monthly.csv",
        ),
        (
            "coal_australia",
            "Coal, Australian",
            "$/mt",
            proc_dir / "coal_australia_monthly.csv",
        ),
    ]

    targets_out: dict[str, Any] = {}
    for key, label, unit, csv_path in targets_cfg:
        targets_out[key] = evaluate_target_walk_forward(
            target_key=key,
            target_label=label,
            unit=unit,
            processed_csv=csv_path,
        )

    full_results = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "evaluation_method": "rolling_origin_walk_forward",
        "horizons": list(HORIZONS),
        "targets": targets_out,
    }

    (eval_dir / "evaluation_results.json").write_text(
        json.dumps(full_results, indent=2), encoding="utf-8"
    )
    (docs_dir / "MODEL_EVALUATION.md").write_text(
        _render_markdown_report(full_results), encoding="utf-8"
    )
    return full_results


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    res = run_evaluation(root)
    for k, v in res["targets"].items():
        print(
            f"[Evaluation: {k}] Selected={v['selected_model']} "
            f"(beats_naive={v['selected_beats_naive']})"
        )

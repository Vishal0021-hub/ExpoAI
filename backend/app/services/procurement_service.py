"""Deterministic procurement landed-cost calculation service.

Implements:
    Total Estimated Cost =
        Cargo Quantity * (Commodity Price + Freight Rate per Tonne) + Additional Costs

Freight rate per tonne MUST be explicitly provided by the user (never silently
converted from freight index points).
"""

from __future__ import annotations

import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.entities import Commodity, HistoricalPrice, ProcurementScenario
from backend.app.services.forecast_service import generate_and_persist_forecast


def _band_cost(
    qty: float,
    commodity_price: float,
    freight_rate: float,
    port_handling_per_mt: float,
    other_charges: float,
    usd_inr: float | None,
) -> dict:
    commodity_cost = round(qty * commodity_price, 2)
    freight_cost = round(qty * freight_rate, 2)
    additional = round(qty * port_handling_per_mt + other_charges, 2)
    total_usd = round(commodity_cost + freight_cost + additional, 2)
    total_inr = round(total_usd * usd_inr, 2) if usd_inr else None
    return {
        "commodity_price_usd_per_mt": round(commodity_price, 2),
        "commodity_cost_usd": commodity_cost,
        "freight_cost_usd": freight_cost,
        "additional_costs_usd": additional,
        "total_landed_cost_usd": total_usd,
        "total_landed_cost_inr": total_inr,
    }


def calculate_procurement_scenarios(
    db: Session,
    project_root: Path,
    commodity_code: str,
    port_code: str,
    cargo_quantity_mt: float,
    freight_rate_usd_per_mt: float,
    commodity_price_usd_per_mt: float | None = None,
    port_handling_usd_per_mt: float = 0.0,
    other_charges_usd: float = 0.0,
    usd_inr_rate: float | None = None,
) -> dict:
    """Compute now vs +1m vs +3m procurement cost scenarios with uncertainty bands."""
    commodity = db.scalar(select(Commodity).where(Commodity.code == commodity_code))
    if commodity is None:
        raise ValueError(f"Unknown commodity code: {commodity_code}")

    latest_price_row = db.scalar(
        select(HistoricalPrice)
        .where(HistoricalPrice.commodity_id == commodity.id)
        .order_by(HistoricalPrice.date.desc())
        .limit(1)
    )
    if latest_price_row is None and commodity_price_usd_per_mt is None:
        raise ValueError(f"No historical price available for {commodity_code}.")

    spot_price = (
        float(commodity_price_usd_per_mt)
        if commodity_price_usd_per_mt is not None
        else float(latest_price_row.value)
    )
    spot_date = latest_price_row.date.isoformat() if latest_price_row else "user-override"

    # Generate 3-month forecast for uncertainty bands (if artifact exists for target)
    fc_points: dict[int, dict] = {}
    model_used = "spot_carry_forward"
    artifact_dir = project_root / "ml" / "artifacts" / commodity_code
    if artifact_dir.exists():
        fc_res = generate_and_persist_forecast(
            db=db,
            project_root=project_root,
            target_type="commodity",
            target_key=commodity_code,
            model_name=None,
            horizon_months=3,
        )
        model_used = fc_res["model_name"]
        for pt in fc_res["forecasts"]:
            fc_points[pt["horizon_month"]] = pt

    now_central = _band_cost(
        cargo_quantity_mt, spot_price, freight_rate_usd_per_mt, port_handling_usd_per_mt, other_charges_usd, usd_inr_rate
    )
    base_total = now_central["total_landed_cost_usd"]

    scenarios = [
        {
            "scenario_label": "Procure Now (Spot / Latest)",
            "horizon_months": 0,
            "target_date": spot_date,
            "central": now_central,
            "low_band": now_central,
            "high_band": now_central,
            "delta_vs_now_usd": 0.0,
            "delta_vs_now_pct": 0.0,
        }
    ]

    for h, label in [(1, "Procure After 1 Month"), (3, "Procure After 3 Months")]:
        pt = fc_points.get(h)
        if pt:
            c_price = pt["predicted_value"]
            l_price = pt["lower_bound"]
            u_price = pt["upper_bound"]
            t_date = pt["forecast_date"]
        else:
            c_price = l_price = u_price = spot_price
            t_date = f"+{h}m"

        central = _band_cost(
            cargo_quantity_mt, c_price, freight_rate_usd_per_mt, port_handling_usd_per_mt, other_charges_usd, usd_inr_rate
        )
        low_b = _band_cost(
            cargo_quantity_mt, l_price, freight_rate_usd_per_mt, port_handling_usd_per_mt, other_charges_usd, usd_inr_rate
        )
        high_b = _band_cost(
            cargo_quantity_mt, u_price, freight_rate_usd_per_mt, port_handling_usd_per_mt, other_charges_usd, usd_inr_rate
        )
        delta_usd = round(central["total_landed_cost_usd"] - base_total, 2)
        delta_pct = round((delta_usd / base_total) * 100.0, 2) if base_total > 0 else 0.0
        scenarios.append(
            {
                "scenario_label": label,
                "horizon_months": h,
                "target_date": t_date,
                "central": central,
                "low_band": low_b,
                "high_band": high_b,
                "delta_vs_now_usd": delta_usd,
                "delta_vs_now_pct": delta_pct,
            }
        )

    assumptions = [
        f"Freight rate (${freight_rate_usd_per_mt:.2f}/mt) is an explicit user-provided assumption, not derived from BDI or PPI index points.",
        f"Port handling (${port_handling_usd_per_mt:.2f}/mt) and other charges (${other_charges_usd:.2f}) are user-editable assumptions.",
        "Indicative scenario analysis only — not a binding vessel charter or commodity quotation; no guaranteed savings.",
    ]

    s1, s3 = scenarios[1], scenarios[2]
    freight_sensitivity_10pct = round(cargo_quantity_mt * freight_rate_usd_per_mt * 0.10, 2)
    commodity_share_pct = (
        round((now_central["commodity_cost_usd"] / base_total) * 100.0, 1)
        if base_total > 0
        else 0.0
    )
    freight_share_pct = (
        round((now_central["freight_cost_usd"] / base_total) * 100.0, 1)
        if base_total > 0
        else 0.0
    )
    insights = [
        f"Cost structure now: Commodity accounts for {commodity_share_pct}% and Freight accounts for {freight_share_pct}% of total landed cost.",
        f"Commodity forecast model used: '{model_used}'. Freight rate is held constant at user assumption ${freight_rate_usd_per_mt:.2f}/mt (±10% freight swing = ±${freight_sensitivity_10pct:,.2f}).",
        f"1-month central scenario delta vs. now: ${s1['delta_vs_now_usd']:+,.2f} ({s1['delta_vs_now_pct']:+.2f}%), driven by commodity forecast movement; 95% band ${s1['low_band']['total_landed_cost_usd']:,.2f} – ${s1['high_band']['total_landed_cost_usd']:,.2f}.",
        f"3-month central scenario delta vs. now: ${s3['delta_vs_now_usd']:+,.2f} ({s3['delta_vs_now_pct']:+.2f}%), driven by commodity forecast movement; 95% band ${s3['low_band']['total_landed_cost_usd']:,.2f} – ${s3['high_band']['total_landed_cost_usd']:,.2f}.",
    ]

    result = {
        "commodity_code": commodity_code,
        "port_code": port_code,
        "cargo_quantity_mt": cargo_quantity_mt,
        "freight_rate_usd_per_mt": freight_rate_usd_per_mt,
        "assumptions_and_disclaimers": assumptions,
        "scenarios": scenarios,
        "decision_insights": insights,
        "metadata": {"forecast_model": model_used, "spot_date": spot_date},
    }

    db.add(
        ProcurementScenario(
            commodity_code=commodity_code,
            port_code=port_code,
            cargo_quantity_mt=cargo_quantity_mt,
            freight_rate_usd_per_mt=freight_rate_usd_per_mt,
            usd_inr_rate=usd_inr_rate,
            port_handling_usd_per_mt=port_handling_usd_per_mt,
            other_charges_usd=other_charges_usd,
            result_json=json.dumps(result),
        )
    )
    db.commit()
    return result

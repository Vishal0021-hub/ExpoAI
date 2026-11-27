"""Initial normalized schema for ExpoAI.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-11-26
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "commodities",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("unit", sa.String(length=32), nullable=False),
        sa.Column("source_name", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_commodities_code", "commodities", ["code"], unique=True)

    op.create_table(
        "historical_prices",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("commodity_id", sa.Integer(), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("value", sa.Float(), nullable=False),
        sa.ForeignKeyConstraint(["commodity_id"], ["commodities.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("commodity_id", "date", name="uq_commodity_date"),
    )
    op.create_index("ix_historical_prices_date", "historical_prices", ["date"])

    op.create_table(
        "freight_indices",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("series_id", sa.String(length=64), nullable=False),
        sa.Column("label", sa.String(length=128), nullable=False),
        sa.Column("unit", sa.String(length=64), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("value", sa.Float(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("series_id", "date", name="uq_freight_series_date"),
    )
    op.create_index("ix_freight_indices_series_id", "freight_indices", ["series_id"])
    op.create_index("ix_freight_indices_date", "freight_indices", ["date"])

    op.create_table(
        "economic_indicators",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("series_id", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("unit", sa.String(length=64), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("value", sa.Float(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("series_id", "date", name="uq_indicator_series_date"),
    )
    op.create_index("ix_economic_indicators_series_id", "economic_indicators", ["series_id"])
    op.create_index("ix_economic_indicators_date", "economic_indicators", ["date"])

    op.create_table(
        "ports",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("port_code", sa.String(length=16), nullable=False),
        sa.Column("port_name", sa.String(length=128), nullable=False),
        sa.Column("short_name", sa.String(length=64), nullable=False),
        sa.Column("state", sa.String(length=64), nullable=False),
        sa.Column("coast", sa.String(length=64), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=False),
        sa.Column("longitude", sa.Float(), nullable=False),
        sa.Column("major_bulk_commodities_json", sa.Text(), nullable=False),
        sa.Column("cargo_handling_context", sa.Text(), nullable=False),
        sa.Column("source_url", sa.String(length=255), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_ports_port_code", "ports", ["port_code"], unique=True)

    op.create_table(
        "forecast_runs",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("target_type", sa.String(length=32), nullable=False),
        sa.Column("target_key", sa.String(length=64), nullable=False),
        sa.Column("model_name", sa.String(length=32), nullable=False),
        sa.Column("train_cutoff_date", sa.String(length=16), nullable=False),
        sa.Column("data_version", sa.String(length=128), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_forecast_runs_target_key", "forecast_runs", ["target_key"])

    op.create_table(
        "forecast_values",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("run_id", sa.Integer(), nullable=False),
        sa.Column("horizon_month", sa.Integer(), nullable=False),
        sa.Column("forecast_date", sa.String(length=16), nullable=False),
        sa.Column("predicted_value", sa.Float(), nullable=False),
        sa.Column("lower_bound", sa.Float(), nullable=False),
        sa.Column("upper_bound", sa.Float(), nullable=False),
        sa.ForeignKeyConstraint(["run_id"], ["forecast_runs.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "model_metrics",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("target_key", sa.String(length=64), nullable=False),
        sa.Column("model_name", sa.String(length=32), nullable=False),
        sa.Column("horizon", sa.String(length=16), nullable=False),
        sa.Column("mae", sa.Float(), nullable=False),
        sa.Column("rmse", sa.Float(), nullable=False),
        sa.Column("mape_pct", sa.Float(), nullable=True),
        sa.Column("beats_naive_rmse", sa.Boolean(), nullable=False),
        sa.Column("is_selected", sa.Boolean(), nullable=False),
        sa.Column("evaluated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("target_key", "model_name", "horizon", name="uq_target_model_horizon"),
    )
    op.create_index("ix_model_metrics_target_key", "model_metrics", ["target_key"])

    op.create_table(
        "procurement_scenarios",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("commodity_code", sa.String(length=64), nullable=False),
        sa.Column("port_code", sa.String(length=16), nullable=False),
        sa.Column("cargo_quantity_mt", sa.Float(), nullable=False),
        sa.Column("freight_rate_usd_per_mt", sa.Float(), nullable=False),
        sa.Column("usd_inr_rate", sa.Float(), nullable=True),
        sa.Column("port_handling_usd_per_mt", sa.Float(), nullable=False),
        sa.Column("other_charges_usd", sa.Float(), nullable=False),
        sa.Column("result_json", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("procurement_scenarios")
    op.drop_table("model_metrics")
    op.drop_table("forecast_values")
    op.drop_table("forecast_runs")
    op.drop_table("ports")
    op.drop_table("economic_indicators")
    op.drop_table("freight_indices")
    op.drop_table("historical_prices")
    op.drop_table("commodities")

"""Forecast feature builder integration test (skipped without DB)."""

from __future__ import annotations

import pytest
from sqlalchemy import text

from ml.features.forecast_features import build_daily_metric
from pipeline.load import make_engine
from pipeline.settings import load_settings


def test_build_daily_metric_revenue():
    s = load_settings()
    if s.db is None:
        pytest.skip("DB not configured")
    try:
        engine = make_engine(s.db)
        with engine.connect() as conn:
            n = conn.execute(text("SELECT COUNT(*) FROM fact_campaign_performance")).scalar() or 0
        if n == 0:
            pytest.skip("no perf rows — run ETL first")
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"MySQL unreachable: {exc}")

    df = build_daily_metric(engine, "revenue")
    assert {"ds", "y"}.issubset(df.columns)
    assert df["ds"].is_monotonic_increasing

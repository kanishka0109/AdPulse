"""Churn feature builder integration test (skipped without DB)."""

from __future__ import annotations

import pytest
from sqlalchemy import text

from ml.features.churn_features import build_churn_features
from pipeline.load import make_engine
from pipeline.settings import load_settings


def test_build_churn_features():
    s = load_settings()
    if s.db is None:
        pytest.skip("DB not configured")
    try:
        engine = make_engine(s.db)
        with engine.connect() as conn:
            n = conn.execute(text("SELECT COUNT(*) FROM fact_customer_behavior")).scalar() or 0
        if n == 0:
            pytest.skip("no behavior rows — run ETL first")
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"MySQL unreachable: {exc}")

    df = build_churn_features(engine)
    assert "is_churned" in df.columns
    assert df["is_churned"].isin([0, 1]).all()

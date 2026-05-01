"""End-to-end ETL smoke test.

Skipped automatically if no MySQL connection is reachable. Otherwise runs the
full ETL on the configured DB and asserts row-count thresholds.
"""

from __future__ import annotations

import pytest
from sqlalchemy import text

from pipeline.etl import run as run_etl
from pipeline.load import make_engine
from pipeline.settings import load_settings


@pytest.fixture(scope="module")
def settings():
    s = load_settings()
    if s.db is None:
        pytest.skip("DB not configured")
    try:
        eng = make_engine(s.db, with_db=False)
        with eng.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"MySQL unreachable: {exc}")
    return s


def test_etl_runs_and_produces_rows(settings):
    run_etl()
    eng = make_engine(settings.db)
    with eng.connect() as conn:
        for tbl in [
            "dim_channel",
            "dim_campaign",
            "dim_customer",
            "fact_campaign_performance",
            "fact_email_performance",
            "fact_customer_behavior",
        ]:
            n = conn.execute(text(f"SELECT COUNT(*) FROM {tbl}")).scalar() or 0
            assert n > 0, f"{tbl} has no rows after ETL"

"""Reusable RFM feature builder."""

from __future__ import annotations

import pandas as pd
from sqlalchemy import Engine, text


def build_rfm_features(engine: Engine) -> pd.DataFrame:
    """Pull RFM features per customer from v_customer_rfm."""
    sql = text("SELECT customer_id, recency_days, frequency, monetary FROM v_customer_rfm")
    with engine.connect() as conn:
        df = pd.read_sql(sql, conn)
    df = df.dropna(subset=["recency_days", "frequency", "monetary"]).copy()
    return df

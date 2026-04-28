"""Builds the churn feature frame from the warehouse."""

from __future__ import annotations

import pandas as pd
from sqlalchemy import Engine, text

CHURN_QUERY = """
SELECT
    cb.customer_id,
    cb.recency_days,
    cb.num_purchases,
    cb.total_spend,
    cb.web_visits,
    cb.accepted_campaigns,
    cb.complained,
    cb.response_last_campaign,
    c.age,
    c.income
FROM fact_customer_behavior cb
JOIN dim_customer c ON c.customer_id = cb.customer_id
"""


def build_churn_features(engine: Engine, recency_threshold_days: int = 60) -> pd.DataFrame:
    """Return a feature DataFrame with `is_churned` label.

    Heuristic: a customer is "churned" if recency_days > threshold.
    Industry-standard binary churn label since the dataset lacks an explicit one.
    """
    with engine.connect() as conn:
        df = pd.read_sql(text(CHURN_QUERY), conn)

    df = df.copy()
    df["is_churned"] = (df["recency_days"].fillna(9999) > recency_threshold_days).astype(int)
    df["income"] = df["income"].fillna(df["income"].median())
    df["age"] = df["age"].fillna(df["age"].median())
    return df

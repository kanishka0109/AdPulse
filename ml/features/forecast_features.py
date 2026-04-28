"""Time-series features for the ROI forecasting model."""

from __future__ import annotations

import pandas as pd
from sqlalchemy import Engine, text


def build_daily_metric(engine: Engine, metric: str = "revenue") -> pd.DataFrame:
    """Return daily aggregated metric ready for Prophet.

    Output: DataFrame[ds, y].
    """
    metric = metric.lower()
    if metric == "revenue":
        agg_expr = "SUM(revenue)"
    elif metric == "spend":
        agg_expr = "SUM(spend)"
    elif metric == "roas":
        agg_expr = "CASE WHEN SUM(spend) > 0 THEN SUM(revenue)/SUM(spend) END"
    else:
        raise ValueError(f"Unsupported metric: {metric!r}")

    sql = text(f"""
        SELECT perf_date AS ds, {agg_expr} AS y
        FROM fact_campaign_performance
        GROUP BY perf_date
        ORDER BY perf_date
        """)
    with engine.connect() as conn:
        df = pd.read_sql(sql, conn)
    df["ds"] = pd.to_datetime(df["ds"])
    df = df.dropna(subset=["y"]).reset_index(drop=True)
    return df

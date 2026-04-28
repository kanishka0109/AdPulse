"""Date parsing helpers — coerce mixed formats to a canonical pandas datetime."""

from __future__ import annotations

import pandas as pd


def coerce_date(series: pd.Series, fmt: str | None = None) -> pd.Series:
    """Best-effort date parser. Returns datetime64[ns]; bad values become NaT."""
    if fmt:
        out = pd.to_datetime(series, format=fmt, errors="coerce")
        if out.isna().mean() < 0.5:
            return out
    return pd.to_datetime(series, errors="coerce", dayfirst=False)


def parse_duration_to_days(series: pd.Series) -> pd.Series:
    """Convert strings like '30 days', '15 Days', '60' to integer days."""
    s = series.astype(str).str.lower().str.replace("days", "", regex=False).str.strip()
    return pd.to_numeric(s, errors="coerce").astype("Int64")

"""DataFrame-to-SQL schema helpers."""

from __future__ import annotations

import pandas as pd


def parse_currency(series: pd.Series) -> pd.Series:
    """Strip $ and commas; coerce to float."""
    s = series.astype(str).str.replace("$", "", regex=False).str.replace(",", "", regex=False).str.strip()
    return pd.to_numeric(s, errors="coerce")


def select_required(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Return df[columns]; missing target columns are added as NA."""
    out = df.copy()
    for c in columns:
        if c not in out.columns:
            out[c] = pd.NA
    return out[columns]


def normalize_str(series: pd.Series, lower: bool = False) -> pd.Series:
    s = series.astype("string").str.strip()
    if lower:
        s = s.str.lower()
    return s

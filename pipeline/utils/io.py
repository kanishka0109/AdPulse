"""CSV read helpers and safe atomic write helpers."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def read_csv(
    path: Path,
    sep: str = ",",
    encoding: str = "utf-8",
    **kwargs,
) -> pd.DataFrame:
    """Read a CSV with sane defaults; tolerates BOM and bad lines."""
    if not path.exists():
        raise FileNotFoundError(f"Raw CSV not found: {path}")
    return pd.read_csv(
        path,
        sep=sep,
        encoding=encoding,
        engine="python",
        on_bad_lines="skip",
        **kwargs,
    )


def write_parquet_atomic(df: pd.DataFrame, dest: Path) -> None:
    """Write a DataFrame to parquet atomically (write-then-rename)."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".tmp")
    df.to_parquet(tmp, index=False)
    tmp.replace(dest)


def write_csv_atomic(df: pd.DataFrame, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".tmp")
    df.to_csv(tmp, index=False)
    tmp.replace(dest)

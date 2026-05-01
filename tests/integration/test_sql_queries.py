"""Run every analytical SQL file against the warehouse and assert it executes."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest
from sqlalchemy import text

from pipeline.load import make_engine
from pipeline.settings import REPO_ROOT, load_settings

SQL_FILES = sorted((REPO_ROOT / "sql" / "analysis").glob("*.sql"))


@pytest.fixture(scope="module")
def engine():
    s = load_settings()
    if s.db is None:
        pytest.skip("DB not configured")
    try:
        eng = make_engine(s.db)
        with eng.connect() as conn:
            conn.execute(text("SELECT 1"))
        return eng
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"MySQL unreachable: {exc}")


@pytest.mark.parametrize("sql_path", SQL_FILES, ids=[p.name for p in SQL_FILES])
def test_sql_file_executes(engine, sql_path: Path):
    sql = sql_path.read_text(encoding="utf-8")
    statements = [s.strip() for s in sql.split(";") if s.strip()]
    last_select = next(
        (s for s in reversed(statements) if s.upper().lstrip().startswith(("SELECT", "WITH"))),
        None,
    )
    if last_select is None:
        pytest.skip(f"{sql_path.name} has no SELECT")
    with engine.connect() as conn:
        df = pd.read_sql(text(last_select), conn)
    assert df.columns.size > 0

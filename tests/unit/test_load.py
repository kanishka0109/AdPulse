"""Unit tests for the SQL guardrail (no DB needed)."""

from __future__ import annotations

import pytest

from chatbot.tools.sql_tool import SafeSQLExecutor, SQLGuardrailError


def _make(default_limit: int = 100, max_limit: int = 1000) -> SafeSQLExecutor:
    return SafeSQLExecutor(
        engine=None,  # type: ignore[arg-type]
        blocked_keywords=["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "TRUNCATE", "CREATE"],
        allowed_tables=["dim_channel", "v_campaign_summary"],
        default_row_limit=default_limit,
        max_row_limit=max_limit,
    )


def test_blocks_drop():
    ex = _make()
    with pytest.raises(SQLGuardrailError):
        ex.validate("DROP TABLE dim_channel")


def test_blocks_insert():
    ex = _make()
    with pytest.raises(SQLGuardrailError):
        ex.validate("INSERT INTO dim_channel VALUES (1)")


def test_rejects_multi_statement():
    ex = _make()
    with pytest.raises(SQLGuardrailError):
        ex.validate("SELECT 1; SELECT 2")


def test_appends_default_limit():
    ex = _make()
    out = ex.validate("SELECT * FROM dim_channel")
    assert out.endswith("LIMIT 100")


def test_keeps_existing_limit():
    ex = _make()
    out = ex.validate("SELECT * FROM dim_channel LIMIT 25")
    assert "LIMIT 25" in out


def test_rejects_too_high_limit():
    ex = _make(max_limit=1000)
    with pytest.raises(SQLGuardrailError):
        ex.validate("SELECT * FROM dim_channel LIMIT 100000")


def test_allows_with_cte():
    ex = _make()
    out = ex.validate("WITH x AS (SELECT 1) SELECT * FROM x")
    assert "WITH" in out.upper()

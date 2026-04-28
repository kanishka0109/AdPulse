"""Read-only, row-limited SQL execution tool used by the SQL agent.

A safe SQL executor for arbitrary SELECT statements. Hard-blocks any DDL/DML
keyword and forces a LIMIT if missing.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

import pandas as pd
from sqlalchemy import Engine, text


class SQLGuardrailError(ValueError):
    pass


@dataclass
class SafeSQLExecutor:
    engine: Engine
    blocked_keywords: list[str]
    allowed_tables: list[str]
    default_row_limit: int = 100
    max_row_limit: int = 1000

    _comment_re = re.compile(r"(--[^\n]*|/\*.*?\*/)", re.DOTALL)
    _semicolons_re = re.compile(r";\s*$")

    def _strip_comments(self, sql: str) -> str:
        return self._comment_re.sub(" ", sql)

    def validate(self, sql: str) -> str:
        cleaned = self._strip_comments(sql).strip()
        cleaned = self._semicolons_re.sub("", cleaned)
        if not cleaned:
            raise SQLGuardrailError("Empty SQL")
        if ";" in cleaned:
            raise SQLGuardrailError("Multiple statements are not allowed")
        upper = cleaned.upper()
        if not upper.lstrip("(").lstrip().startswith(("SELECT", "WITH")):
            raise SQLGuardrailError("Only SELECT / WITH statements are allowed")
        for kw in self.blocked_keywords:
            if re.search(rf"\b{re.escape(kw.upper())}\b", upper):
                raise SQLGuardrailError(f"Blocked keyword: {kw}")
        if " LIMIT " not in upper:
            cleaned = f"{cleaned} LIMIT {self.default_row_limit}"
        else:
            m = re.search(r"\bLIMIT\s+(\d+)", upper)
            if m and int(m.group(1)) > self.max_row_limit:
                raise SQLGuardrailError(f"Requested LIMIT exceeds max ({self.max_row_limit})")
        return cleaned

    def run(self, sql: str) -> pd.DataFrame:
        safe_sql = self.validate(sql)
        with self.engine.connect() as conn:
            return pd.read_sql(text(safe_sql), conn)

    def run_to_string(self, sql: str, max_rows_display: int = 25) -> str:
        df = self.run(sql)
        if df.empty:
            return "(no rows)"
        head = df.head(max_rows_display)
        more = len(df) - len(head)
        out = head.to_string(index=False)
        if more > 0:
            out += f"\n... ({more} more rows)"
        return out


def build_executor(engine: Engine, guardrails: dict[str, Any]) -> SafeSQLExecutor:
    return SafeSQLExecutor(
        engine=engine,
        blocked_keywords=guardrails.get("blocked_keywords", []),
        allowed_tables=guardrails.get("allowed_tables", []),
        default_row_limit=int(guardrails.get("default_row_limit", 100)),
        max_row_limit=int(guardrails.get("max_row_limit", 1000)),
    )

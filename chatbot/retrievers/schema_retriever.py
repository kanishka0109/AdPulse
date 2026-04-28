"""Lightweight schema description for the chatbot prompt.

Returns a compact textual description of the warehouse — used as part of the
system prompt. (A vector-DB retriever could be added later for very wide
schemas; for AdPulse the schema is small enough to inline.)
"""

from __future__ import annotations

from sqlalchemy import Engine, text


def describe_schema(engine: Engine, allowed_tables: list[str]) -> str:
    """Return a `CREATE TABLE`-ish summary for each allowed table."""
    parts: list[str] = []
    with engine.connect() as conn:
        for table in allowed_tables:
            rows = conn.execute(
                text("""
                    SELECT column_name, data_type, is_nullable
                    FROM information_schema.columns
                    WHERE table_schema = DATABASE() AND table_name = :t
                    ORDER BY ordinal_position
                    """),
                {"t": table},
            ).all()
            if not rows:
                continue
            cols = ",\n  ".join(
                f"{name} {dtype}{' NULL' if nullable == 'YES' else ' NOT NULL'}" for name, dtype, nullable in rows
            )
            parts.append(f"TABLE {table} (\n  {cols}\n)")
    return "\n\n".join(parts)

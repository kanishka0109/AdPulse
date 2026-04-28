"""SQLAlchemy engine factory and idempotent loaders for each warehouse table.

Strategy: truncate target table inside a transaction, then bulk-insert. Re-running
the pipeline is safe and produces the same final state. Bootstrap (CREATE
DATABASE / DDL / seeds / views) is also handled here so a fresh MySQL instance
can be initialized end-to-end from Python alone.
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
from sqlalchemy import Engine, create_engine, text

from pipeline.logging_config import get_logger
from pipeline.settings import REPO_ROOT, DBSettings, Settings

log = get_logger(__name__)

SCHEMA_DIR = REPO_ROOT / "database" / "schema"
SEEDS_DIR = REPO_ROOT / "database" / "seeds"
VIEWS_DIR = REPO_ROOT / "database" / "views"


def make_engine(db: DBSettings, *, with_db: bool = True) -> Engine:
    url = db.url if with_db else db.url_no_db
    return create_engine(url, pool_pre_ping=True, pool_recycle=1800, future=True)


# ---------------------------------------------------------------------------
# DDL bootstrap
# ---------------------------------------------------------------------------
_SQL_STATEMENT_SPLIT = re.compile(r";\s*\n", re.MULTILINE)


def _split_statements(sql_text: str) -> list[str]:
    return [stmt.strip() for stmt in _SQL_STATEMENT_SPLIT.split(sql_text) if stmt.strip()]


def _exec_sql_file(engine: Engine, path: Path) -> None:
    sql_text = path.read_text(encoding="utf-8")
    statements = _split_statements(sql_text)
    if not statements:
        return
    with engine.begin() as conn:
        for stmt in statements:
            conn.execute(text(stmt))


def bootstrap_database(settings: Settings) -> Engine:
    """Apply schema/, seeds/, views/ in sorted order. Returns engine bound to db."""
    if settings.db is None:
        raise RuntimeError("DB settings missing — check .env DB_* variables.")

    server_engine = make_engine(settings.db, with_db=False)
    create_db_path = SCHEMA_DIR / "001_create_database.sql"
    if create_db_path.exists():
        log.info("Applying %s", create_db_path.name)
        _exec_sql_file(server_engine, create_db_path)

    db_engine = make_engine(settings.db, with_db=True)

    for sql_path in sorted(SCHEMA_DIR.glob("*.sql")):
        if sql_path.name == "001_create_database.sql":
            continue
        log.info("Applying %s", sql_path.name)
        _exec_sql_file(db_engine, sql_path)

    for sql_path in sorted(SEEDS_DIR.glob("*.sql")):
        log.info("Seeding %s", sql_path.name)
        _exec_sql_file(db_engine, sql_path)

    for sql_path in sorted(VIEWS_DIR.glob("*.sql")):
        log.info("Creating view %s", sql_path.name)
        _exec_sql_file(db_engine, sql_path)

    return db_engine


# ---------------------------------------------------------------------------
# Loaders
# ---------------------------------------------------------------------------
def truncate_table(engine: Engine, table: str) -> None:
    with engine.begin() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        conn.execute(text(f"TRUNCATE TABLE {table}"))
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))


def load_dim_campaign(engine: Engine, df: pd.DataFrame, channel_lookup: dict[str, int]) -> int:
    if df.empty:
        return 0
    out = df.copy()
    out["channel_id"] = out["channel_name"].map(channel_lookup)
    cols = [
        "campaign_id",
        "campaign_name",
        "company",
        "campaign_type",
        "campaign_goal",
        "target_audience",
        "customer_segment",
        "location",
        "language",
        "duration_days",
        "channel_id",
    ]
    out = out[cols].drop_duplicates(subset=["campaign_id"], keep="first")
    out.to_sql("dim_campaign", engine, if_exists="append", index=False, chunksize=2000)
    return len(out)


def load_dim_customer(engine: Engine, df: pd.DataFrame) -> int:
    if df.empty:
        return 0
    out = df.drop_duplicates(subset=["customer_id"], keep="first")
    out.to_sql("dim_customer", engine, if_exists="append", index=False, chunksize=2000)
    return len(out)


def load_fact_campaign_performance(engine: Engine, df: pd.DataFrame, channel_lookup: dict[str, int]) -> int:
    if df.empty:
        return 0
    out = df.copy()
    out["channel_id"] = out["channel_name"].map(channel_lookup)
    cols = [
        "campaign_id",
        "channel_id",
        "perf_date",
        "impressions",
        "clicks",
        "conversions",
        "spend",
        "revenue",
        "conversion_rate",
        "engagement_score",
        "roi_reported",
    ]
    out = out[cols]
    out.to_sql("fact_campaign_performance", engine, if_exists="append", index=False, chunksize=5000)
    return len(out)


def load_fact_email_performance(engine: Engine, df: pd.DataFrame) -> int:
    if df.empty:
        return 0
    df.to_sql("fact_email_performance", engine, if_exists="append", index=False, chunksize=2000)
    return len(df)


def load_fact_customer_behavior(engine: Engine, df: pd.DataFrame) -> int:
    if df.empty:
        return 0
    df.to_sql("fact_customer_behavior", engine, if_exists="append", index=False, chunksize=2000)
    return len(df)


def fetch_channel_lookup(engine: Engine) -> dict[str, int]:
    with engine.connect() as conn:
        rows = conn.execute(text("SELECT channel_id, channel_name FROM dim_channel")).all()
    return {name: cid for cid, name in rows}

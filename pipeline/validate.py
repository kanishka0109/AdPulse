"""Post-load data-quality checks. Raises ValidationError on failure."""

from __future__ import annotations

from sqlalchemy import Engine, text

from pipeline.logging_config import get_logger
from pipeline.settings import Settings

log = get_logger(__name__)


class ValidationError(RuntimeError):
    pass


def _row_count(engine: Engine, table: str) -> int:
    with engine.connect() as conn:
        return conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar() or 0


def _orphan_count(engine: Engine, fact: str, fact_fk: str, dim: str, dim_pk: str) -> int:
    sql = text(f"""
        SELECT COUNT(*) FROM {fact} f
        LEFT JOIN {dim} d ON d.{dim_pk} = f.{fact_fk}
        WHERE f.{fact_fk} IS NOT NULL AND d.{dim_pk} IS NULL
        """)
    with engine.connect() as conn:
        return conn.execute(sql).scalar() or 0


def validate_warehouse(engine: Engine, settings: Settings) -> dict[str, int]:
    """Run all checks. Returns row counts; raises on critical failures."""
    min_rows = (settings.validation or {}).get("min_rows", {})
    counts: dict[str, int] = {}

    for table in [
        "dim_channel",
        "dim_campaign",
        "dim_customer",
        "fact_campaign_performance",
        "fact_email_performance",
        "fact_customer_behavior",
    ]:
        counts[table] = _row_count(engine, table)
        log.info("Row count %s: %d", table, counts[table])
        threshold = min_rows.get(table, 0)
        if counts[table] < threshold:
            raise ValidationError(f"{table} has {counts[table]} rows, expected at least {threshold}")

    orphans_campaign = _orphan_count(engine, "fact_campaign_performance", "campaign_id", "dim_campaign", "campaign_id")
    if orphans_campaign:
        raise ValidationError(
            f"fact_campaign_performance has {orphans_campaign} rows whose campaign_id is missing from dim_campaign"
        )

    orphans_customer = _orphan_count(engine, "fact_customer_behavior", "customer_id", "dim_customer", "customer_id")
    if orphans_customer:
        raise ValidationError(f"fact_customer_behavior has {orphans_customer} orphan customer_ids")

    log.info("Validation OK")
    return counts

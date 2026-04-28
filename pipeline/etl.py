"""Main ETL orchestration entry point.

Steps:
  1. Bootstrap MySQL (CREATE DATABASE, schema/, seeds/, views/) — idempotent.
  2. Read each raw CSV.
  3. Run dataset-specific cleaning.
  4. Truncate target tables (idempotency).
  5. Bulk-insert into dim/fact tables in dependency order.
  6. Validate row counts and referential integrity.

Run: `python -m pipeline.etl` or `make etl`.
"""

from __future__ import annotations

import sys
from typing import Any

import pandas as pd

from pipeline.clean import (
    clean_campaign_logs,
    clean_customers,
    clean_email_crm,
    clean_social_ads,
)
from pipeline.load import (
    bootstrap_database,
    fetch_channel_lookup,
    load_dim_campaign,
    load_dim_customer,
    load_fact_campaign_performance,
    load_fact_customer_behavior,
    load_fact_email_performance,
    truncate_table,
)
from pipeline.logging_config import configure_logging, get_logger
from pipeline.settings import Settings, load_settings
from pipeline.utils.io import read_csv
from pipeline.validate import validate_warehouse

log = get_logger(__name__)


def _read_source(settings: Settings, key: str) -> pd.DataFrame | None:
    src: dict[str, Any] | None = settings.sources.get(key)
    if not src:
        log.warning("Source %s missing from pipeline.yaml — skipping", key)
        return None
    path = settings.raw_dir / src["file"]
    if not path.exists():
        log.warning("Source file %s not found — skipping", path)
        return None
    log.info("Reading %s (%s)", key, path.name)
    return read_csv(path, sep=src.get("sep", ","), encoding=src.get("encoding", "utf-8"))


def run() -> None:
    configure_logging()
    settings = load_settings()
    if settings.db is None:
        log.error("DB settings missing — populate .env first.")
        sys.exit(1)

    # --- 1. Bootstrap ---------------------------------------------------------
    log.info("Bootstrapping MySQL database/schema/seeds/views")
    engine = bootstrap_database(settings)
    channel_lookup = fetch_channel_lookup(engine)
    log.info("Loaded %d canonical channels", len(channel_lookup))

    # --- 2/3. Read & clean ----------------------------------------------------
    social_raw = _read_source(settings, "social_ads")
    logs_raw = _read_source(settings, "campaign_logs")
    customers_raw = _read_source(settings, "customers")
    crm_raw = _read_source(settings, "email_crm")

    social_clean = clean_social_ads(social_raw) if social_raw is not None else pd.DataFrame()
    logs_clean = clean_campaign_logs(logs_raw) if logs_raw is not None else pd.DataFrame()
    customer_dim, customer_fact = (
        clean_customers(customers_raw) if customers_raw is not None else (pd.DataFrame(), pd.DataFrame())
    )
    email_clean = clean_email_crm(crm_raw) if crm_raw is not None else pd.DataFrame()

    log.info(
        "Cleaned rows — social=%d logs=%d customers=%d email=%d",
        len(social_clean),
        len(logs_clean),
        len(customer_dim),
        len(email_clean),
    )

    # Combine campaign sources for dim_campaign + fact_campaign_performance.
    campaigns_combined = pd.concat([social_clean, logs_clean], ignore_index=True)

    # --- 4. Truncate (dependency-safe order) ----------------------------------
    if (settings.load or {}).get("truncate_before_load", True):
        for tbl in [
            "fact_campaign_performance",
            "fact_email_performance",
            "fact_customer_behavior",
            "dim_campaign",
            "dim_customer",
        ]:
            log.info("Truncating %s", tbl)
            truncate_table(engine, tbl)

    # --- 5. Load --------------------------------------------------------------
    if not campaigns_combined.empty:
        n = load_dim_campaign(engine, campaigns_combined, channel_lookup)
        log.info("Loaded dim_campaign: %d rows", n)
        n = load_fact_campaign_performance(engine, campaigns_combined, channel_lookup)
        log.info("Loaded fact_campaign_performance: %d rows", n)

    if not customer_dim.empty:
        n = load_dim_customer(engine, customer_dim)
        log.info("Loaded dim_customer: %d rows", n)
        n = load_fact_customer_behavior(engine, customer_fact)
        log.info("Loaded fact_customer_behavior: %d rows", n)

    if not email_clean.empty:
        n = load_fact_email_performance(engine, email_clean)
        log.info("Loaded fact_email_performance: %d rows", n)

    # --- 6. Validate ----------------------------------------------------------
    counts = validate_warehouse(engine, settings)
    log.info("ETL complete — final row counts: %s", counts)


if __name__ == "__main__":
    run()

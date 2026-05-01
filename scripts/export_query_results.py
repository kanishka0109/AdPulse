"""Run every SQL file in sql/analysis/ and write results as CSVs to data/exports/.

Useful when BI tools want CSVs instead of a live DB connection, and as the
data source for the n8n weekly digest.
"""

from __future__ import annotations

import pandas as pd
from sqlalchemy import text

from pipeline.load import make_engine
from pipeline.logging_config import configure_logging, get_logger
from pipeline.settings import REPO_ROOT, load_settings

log = get_logger(__name__)


def main() -> None:
    configure_logging()
    settings = load_settings()
    if settings.db is None:
        raise RuntimeError("DB not configured")
    engine = make_engine(settings.db)
    out_dir = settings.exports_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    for sql_path in sorted((REPO_ROOT / "sql" / "analysis").glob("*.sql")):
        sql_text = sql_path.read_text(encoding="utf-8")
        statements = [s.strip() for s in sql_text.split(";") if s.strip()]
        last = next(
            (s for s in reversed(statements) if s.upper().lstrip().startswith(("SELECT", "WITH"))),
            None,
        )
        if not last:
            continue
        with engine.connect() as conn:
            df = pd.read_sql(text(last), conn)
        out = out_dir / f"{sql_path.stem}.csv"
        df.to_csv(out, index=False)
        log.info("Wrote %s (%d rows)", out, len(df))


if __name__ == "__main__":
    main()

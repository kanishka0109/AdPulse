# ETL design

## Pipeline shape
1. **Bootstrap** (`pipeline/load.py:bootstrap_database`) — apply schema, seeds,
   views in sorted order. All DDL is `CREATE … IF NOT EXISTS` /
   `CREATE OR REPLACE VIEW`, so a re-run is a no-op.
2. **Read** raw CSVs from `data/raw/`.
3. **Clean** with pure functions in `pipeline/clean.py` — same input always
   produces the same output, no I/O.
4. **Truncate** target fact and dim tables (FK_CHECKS off briefly).
5. **Load** in dependency order (dims first, then facts).
6. **Validate** row counts and FK orphans (`pipeline/validate.py`).

## Idempotency
The pipeline targets *steady-state*, not delta loads:
- Truncate-and-replace facts on every run.
- DDL is guarded.
- Re-running the same input always reaches the same final state.

This is appropriate for the Kaggle datasets, where the source is a static
snapshot. A streaming variant would replace the truncate step with an upsert
strategy.

## Failure modes
- **Source CSV missing** — `_read_source` warns and skips that source; ETL
  continues with what it has.
- **Bad row in CSV** — `pd.read_csv(on_bad_lines="skip")` drops it.
- **Validation fail** — raises `ValidationError`; CI / smoke test exits non-zero.

## Logging
All stages log via the loggers in `configs/logging.yaml`. The rotating file
handler writes to `data/processed/adpulse.log`.

# Incident response runbook

## ETL fails

1. Check `data/processed/adpulse.log` (rotating file, last 5 MB).
2. Most common causes:
   - **MySQL auth error / `caching_sha2_password`** — install `cryptography`
     (`pip install cryptography`).
   - **Missing CSV** — `data/raw/<file>` does not match `configs/pipeline.yaml`.
   - **`ValidationError`** — a table came up short. Inspect actual row counts
     vs `docs/data_model.md`.
3. Fix root cause; re-run `python -m pipeline.etl`. The pipeline is
   truncate-and-replace, so a partial state never persists.

## Chatbot returns "Blocked keyword"

The SQL guardrail caught a non-SELECT statement. Either:
- The LLM hallucinated DDL — adjust the system prompt.
- A user passed an explicit `INSERT/UPDATE/...`. This is intentional.

## Chatbot returns "DB not configured"

`.env` is missing or malformed. Confirm `DB_HOST`, `DB_PORT`, `DB_USER`,
`DB_PASSWORD`, `DB_NAME`.

## Power BI dashboard not refreshing

1. Power BI Desktop → Home → Refresh. Look at the data source error.
2. If `MySQL connector` not installed → install `mysql-connector-net` or
   switch to ODBC.
3. If query times out, swap from DirectQuery to Import and run the
   `scripts/export_query_results.sh` CSV fallback.

## ML model card shows AUC = 1.0

You hit data leakage. Check `configs/ml.yaml:churn.features` — the label
(`is_churned`) is derived from `recency_days`, so that column must NOT be in
the feature list.

## Forecast falls back to "linear"

Prophet's native dependency (`cmdstanpy`) failed to install (common on
Windows). The `ForecastModel` falls back to a linear regression with std-dev
intervals so the pipeline still completes. To fix, install Prophet from
conda-forge or use WSL.

# Data refresh runbook

Run weekly, or whenever a fresh CSV drops into `data/raw/`.

1. **Drop** new CSVs into `data/raw/` (file names must match `configs/pipeline.yaml`).
2. **Profile** (optional):
   ```bash
   python -m pipeline.profile
   ```
3. **Run ETL**:
   ```bash
   bash scripts/run_etl.sh
   ```
4. **Re-train ML models** (their artifacts are out-of-date once new data lands):
   ```bash
   python -m ml.training.train_churn
   python -m ml.training.train_clustering
   python -m ml.training.train_forecast
   ```
5. **Refresh dashboards** — Power BI / Tableau pull live from MySQL on
   DirectQuery; no manual step needed.
6. **Send weekly digest** (the Monday-08:00 n8n cron, or manually):
   ```bash
   python -m automation.scripts.send_slack_digest
   ```

## Expected duration
- Profiling: ~3 min for the bundled CSVs
- ETL: ~3 min
- ML training: ~1 min total

## Validation
After ETL, the orchestrator prints final row counts. Compare against
`docs/data_model.md`. If the counts are < 80% of expected, investigate
upstream CSV quality before publishing dashboards.

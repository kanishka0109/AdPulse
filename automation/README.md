# Automation

Two modes: **n8n** for visual scheduling (`automation/n8n/`) or **plain
Python scripts** (`automation/scripts/`) for cron / Airflow.

## Manual run
```bash
python -m automation.scripts.send_slack_digest    # needs SLACK_WEBHOOK_URL
python -m automation.scripts.send_email_digest    # needs SMTP_* env vars
```

## n8n
1. `docker compose up -d` (n8n at http://localhost:5678).
2. n8n UI → Import from File → `automation/n8n/weekly_digest.workflow.json`.
3. Configure credentials per `automation/n8n/credentials.example.json`.
4. Activate the workflow. It fires every Monday at 08:00 UTC.

## Schedule
The default is Monday 08:00 UTC. Change by editing the `cronExpression`
field in `weekly_digest.workflow.json`.

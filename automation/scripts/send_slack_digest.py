"""Post the weekly digest to a Slack webhook.

Run manually: `python -m automation.scripts.send_slack_digest`
Or schedule via n8n / cron.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.request
from urllib.error import URLError

import pandas as pd
from sqlalchemy import text

from pipeline.load import make_engine
from pipeline.logging_config import configure_logging, get_logger
from pipeline.settings import load_settings

log = get_logger(__name__)


SUMMARY_SQL = """
SELECT
    ch.channel_name,
    ROUND(SUM(f.spend), 2)   AS spend,
    ROUND(SUM(f.revenue), 2) AS revenue,
    ROUND(SUM(f.revenue) / NULLIF(SUM(f.spend), 0), 3) AS roas
FROM fact_campaign_performance f
LEFT JOIN dim_channel ch ON ch.channel_id = f.channel_id
WHERE f.perf_date >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
GROUP BY ch.channel_name
ORDER BY revenue DESC
"""


def build_blocks(df: pd.DataFrame) -> list[dict]:
    if df.empty:
        return [
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": "*AdPulse weekly digest:* no data in the last 7 days."},
            }
        ]
    table_lines = ["```", f"{'channel':<14}{'spend':>12}{'revenue':>14}{'roas':>10}"]
    for _, row in df.iterrows():
        table_lines.append(
            f"{str(row['channel_name'])[:14]:<14}"
            f"{row['spend']:>12,.2f}"
            f"{row['revenue']:>14,.2f}"
            f"{(row['roas'] or 0):>10.3f}"
        )
    table_lines.append("```")
    return [
        {"type": "header", "text": {"type": "plain_text", "text": "AdPulse Weekly Digest"}},
        {"type": "section", "text": {"type": "mrkdwn", "text": "Last 7 days, by channel:"}},
        {"type": "section", "text": {"type": "mrkdwn", "text": "\n".join(table_lines)}},
    ]


def post(webhook_url: str, payload: dict) -> None:
    req = urllib.request.Request(
        webhook_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        log.info("Slack response: %s", resp.status)


def main() -> int:
    configure_logging()
    settings = load_settings()
    if settings.db is None:
        log.error("DB not configured")
        return 1
    webhook = os.environ.get("SLACK_WEBHOOK_URL", "").strip()
    if not webhook or webhook.startswith("https://hooks.slack.com/services/XXX"):
        log.error("Set SLACK_WEBHOOK_URL in .env first")
        return 1

    engine = make_engine(settings.db)
    with engine.connect() as conn:
        df = pd.read_sql(text(SUMMARY_SQL), conn)
    payload = {"blocks": build_blocks(df)}

    try:
        post(webhook, payload)
    except URLError as exc:
        log.error("Slack post failed: %s", exc)
        return 1
    log.info("Posted weekly digest to Slack")
    return 0


if __name__ == "__main__":
    sys.exit(main())

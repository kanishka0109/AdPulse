"""Email the weekly digest via SMTP.

Reads SMTP_* env vars. Useful for plain SMTP where Slack is not available.
"""

from __future__ import annotations

import os
import smtplib
import sys
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import pandas as pd
from sqlalchemy import text

from automation.scripts.send_slack_digest import SUMMARY_SQL
from pipeline.load import make_engine
from pipeline.logging_config import configure_logging, get_logger
from pipeline.settings import load_settings

log = get_logger(__name__)


def render_html(df: pd.DataFrame) -> str:
    if df.empty:
        return "<p>No data in the last 7 days.</p>"
    return f"""
    <h2 style="font-family:sans-serif">AdPulse weekly digest</h2>
    <p style="font-family:sans-serif">Last 7 days, by channel:</p>
    {df.to_html(index=False, border=0)}
    """


def main() -> int:
    configure_logging()
    settings = load_settings()
    if settings.db is None:
        log.error("DB not configured")
        return 1

    needed = ["SMTP_HOST", "SMTP_PORT", "SMTP_USER", "SMTP_PASSWORD", "SMTP_FROM", "SMTP_TO"]
    missing = [k for k in needed if not os.environ.get(k)]
    if missing:
        log.error("Missing SMTP env vars: %s", ", ".join(missing))
        return 1

    engine = make_engine(settings.db)
    with engine.connect() as conn:
        df = pd.read_sql(text(SUMMARY_SQL), conn)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = "AdPulse — weekly digest"
    msg["From"] = os.environ["SMTP_FROM"]
    msg["To"] = os.environ["SMTP_TO"]
    msg.attach(MIMEText(render_html(df), "html"))

    with smtplib.SMTP(os.environ["SMTP_HOST"], int(os.environ["SMTP_PORT"])) as smtp:
        smtp.starttls()
        smtp.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
        smtp.send_message(msg)

    log.info("Email digest sent to %s", os.environ["SMTP_TO"])
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""LangChain SQL agent construction.

The agent strategy:
1. Build a system prompt that embeds the warehouse schema + few-shot examples.
2. Ask the LLM to produce ONE SQL statement.
3. Run it through `SafeSQLExecutor` (read-only guardrails).
4. Ask the LLM to render a short narrative + table.

If no LLM API key is configured, `OfflineAgent` falls back to a keyword-based
SQL builder so the chatbot is still demonstrable without paid credentials.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from sqlalchemy import Engine

from chatbot.config import load_chatbot_config
from chatbot.retrievers.schema_retriever import describe_schema
from chatbot.tools.sql_tool import SafeSQLExecutor, SQLGuardrailError, build_executor
from pipeline.load import make_engine
from pipeline.logging_config import get_logger
from pipeline.settings import REPO_ROOT, load_settings

log = get_logger(__name__)


@dataclass
class AgentResponse:
    answer: str
    sql: str | None
    rows_text: str | None
    error: str | None = None


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def _build_system_prompt(executor: SafeSQLExecutor, cfg: dict[str, Any]) -> str:
    sys_prompt_path = REPO_ROOT / cfg["agent"]["system_prompt_path"]
    few_shot_path = REPO_ROOT / "chatbot" / "prompts" / "few_shot_examples.md"
    schema = describe_schema(executor.engine, executor.allowed_tables)
    sys_prompt = _read_text(sys_prompt_path).replace("{schema}", schema)
    few_shot = _read_text(few_shot_path)
    return f"{sys_prompt}\n\n# Examples\n{few_shot}"


# ---------------------------------------------------------------------------
# Online agent — backed by an LLM
# ---------------------------------------------------------------------------
class LLMAgent:
    def __init__(self, executor: SafeSQLExecutor, cfg: dict[str, Any]):
        self.executor = executor
        self.cfg = cfg
        self.system_prompt = _build_system_prompt(executor, cfg)
        self._llm = self._make_llm()

    def _make_llm(self):
        provider = self.cfg["llm"].get("provider", "openai")
        model = self.cfg["llm"]["model"]
        temperature = float(self.cfg["llm"].get("temperature", 0))
        if provider == "openai":
            from langchain_openai import ChatOpenAI

            return ChatOpenAI(model=model, temperature=temperature)
        if provider == "anthropic":
            from langchain_anthropic import ChatAnthropic  # type: ignore

            return ChatAnthropic(model=model, temperature=temperature)
        raise ValueError(f"Unsupported provider: {provider}")

    def _extract_sql(self, text: str) -> str | None:
        m = re.search(r"```sql\s*(.*?)```", text, re.DOTALL | re.IGNORECASE)
        if m:
            return m.group(1).strip()
        m = re.search(r"```\s*(SELECT|WITH).*?```", text, re.DOTALL | re.IGNORECASE)
        if m:
            return m.group(0).strip("`").strip()
        return None

    def ask(self, question: str) -> AgentResponse:
        from langchain_core.messages import HumanMessage, SystemMessage

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(
                content=(
                    f"Question: {question}\n\n"
                    "Respond with ONE SQL query in a ```sql block, then a brief narrative. "
                    "Do not run the query — I will execute it."
                )
            ),
        ]
        sql_msg = self._llm.invoke(messages)
        raw = sql_msg.content if hasattr(sql_msg, "content") else str(sql_msg)
        sql = self._extract_sql(raw)
        if not sql:
            return AgentResponse(answer=raw, sql=None, rows_text=None, error="No SQL found in LLM response")
        try:
            rows_text = self.executor.run_to_string(sql)
        except SQLGuardrailError as exc:
            return AgentResponse(answer=raw, sql=sql, rows_text=None, error=str(exc))

        narrate = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(
                content=(
                    f"Question: {question}\n"
                    f"SQL I ran:\n```sql\n{sql}\n```\n"
                    f"Result rows:\n{rows_text}\n\n"
                    "Write a one-paragraph narrative answer (≤ 4 sentences). "
                    "Do not repeat the table or SQL."
                )
            ),
        ]
        narrative_msg = self._llm.invoke(narrate)
        answer = narrative_msg.content if hasattr(narrative_msg, "content") else str(narrative_msg)
        return AgentResponse(answer=answer.strip(), sql=sql, rows_text=rows_text)


# ---------------------------------------------------------------------------
# Offline fallback — keyword-based SQL builder
# ---------------------------------------------------------------------------
class OfflineAgent:
    """Routes a small set of canonical questions to pre-written SQL.

    Used when no LLM API key is configured. The fallback is intentionally
    narrow: it answers a handful of canonical questions; anything else returns
    a helpful "set OPENAI_API_KEY" message.
    """

    PATTERNS: list[tuple[str, str]] = [
        (
            r"top.*campaign|best.*campaign|highest.*roas",
            """SELECT campaign_name, channel_name, ROUND(roas, 3) AS roas,
                      ROUND(spend, 2) AS spend, ROUND(revenue, 2) AS revenue
               FROM v_campaign_summary
               WHERE spend > 0
               ORDER BY roas DESC
               LIMIT 10""",
        ),
        (
            r"channel.*(spend|revenue|attribution|performance)|spend.*channel",
            """SELECT ch.channel_name,
                      ROUND(SUM(f.spend), 2)   AS spend,
                      ROUND(SUM(f.revenue), 2) AS revenue,
                      ROUND(SUM(f.revenue) / NULLIF(SUM(f.spend),0), 3) AS roas
               FROM fact_campaign_performance f
               LEFT JOIN dim_channel ch ON ch.channel_id = f.channel_id
               GROUP BY ch.channel_name
               ORDER BY revenue DESC
               LIMIT 20""",
        ),
        (
            r"email.*(open|funnel|click)",
            """SELECT last_campaign_name, emails_sent,
                      ROUND(open_rate, 4) AS open_rate,
                      ROUND(click_through_rate, 4) AS ctor
               FROM v_email_funnel
               ORDER BY emails_sent DESC
               LIMIT 10""",
        ),
        (
            r"rfm|segment|champion|loyal",
            """SELECT
                   CASE
                       WHEN r_score = 1 AND f_score <= 2 AND m_score <= 2 THEN 'Champion'
                       WHEN r_score <= 2 AND f_score <= 2                   THEN 'Loyal'
                       WHEN r_score <= 2 AND f_score >= 3                   THEN 'Recent'
                       WHEN r_score >= 4 AND f_score <= 2                   THEN 'At Risk'
                       WHEN r_score = 5 AND f_score >= 4                    THEN 'Lost'
                       ELSE 'Potential'
                   END AS segment,
                   COUNT(*) AS customers
               FROM v_customer_rfm
               GROUP BY segment
               ORDER BY customers DESC""",
        ),
        (
            r"cpa|cost per acquisition",
            """SELECT channel_name,
                      ROUND(SUM(spend) / NULLIF(SUM(conversions),0), 2) AS cpa
               FROM v_campaign_summary
               GROUP BY channel_name
               ORDER BY cpa ASC
               LIMIT 10""",
        ),
        (
            r"audience|target",
            """SELECT c.target_audience,
                      ROUND(SUM(f.spend) / NULLIF(SUM(f.conversions),0), 2) AS cpa,
                      ROUND(SUM(f.revenue) / NULLIF(SUM(f.spend),0), 3) AS roas
               FROM fact_campaign_performance f
               JOIN dim_campaign c ON c.campaign_id = f.campaign_id
               WHERE c.target_audience IS NOT NULL
               GROUP BY c.target_audience
               ORDER BY roas DESC
               LIMIT 10""",
        ),
    ]

    DEFAULT_SQL = "SELECT 'Set OPENAI_API_KEY in .env to enable full natural-language Q&A.' AS hint LIMIT 1"

    def __init__(self, executor: SafeSQLExecutor) -> None:
        self.executor = executor

    def ask(self, question: str) -> AgentResponse:
        q = question.lower()
        sql = self.DEFAULT_SQL
        for pattern, candidate in self.PATTERNS:
            if re.search(pattern, q):
                sql = candidate
                break
        try:
            rows_text = self.executor.run_to_string(sql)
        except SQLGuardrailError as exc:
            return AgentResponse(answer="", sql=sql, rows_text=None, error=str(exc))
        return AgentResponse(
            answer="(offline mode — pattern-matched response. Set OPENAI_API_KEY for full LLM.)",
            sql=sql,
            rows_text=rows_text,
        )


# ---------------------------------------------------------------------------
# Factory
# ---------------------------------------------------------------------------
def build_agent() -> LLMAgent | OfflineAgent:
    settings = load_settings()
    if settings.db is None:
        raise RuntimeError("DB not configured")
    cfg = load_chatbot_config()
    engine: Engine = make_engine(settings.db)
    executor = build_executor(engine, cfg.get("guardrails", {}))

    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if api_key and not api_key.startswith("your_") and cfg["llm"].get("provider") == "openai":
        try:
            return LLMAgent(executor, cfg)
        except Exception as exc:  # noqa: BLE001
            log.warning("Falling back to OfflineAgent: %s", exc)

    anth_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if anth_key and not anth_key.startswith("your_") and cfg["llm"].get("provider") == "anthropic":
        try:
            return LLMAgent(executor, cfg)
        except Exception as exc:  # noqa: BLE001
            log.warning("Falling back to OfflineAgent: %s", exc)

    log.info("No LLM key configured — using OfflineAgent")
    return OfflineAgent(executor)

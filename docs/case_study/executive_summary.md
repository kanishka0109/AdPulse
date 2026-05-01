# Executive summary

**AdPulse** is a one-command marketing analytics platform: it ingests four
real Kaggle datasets through a Python ETL into a MySQL star schema, exposes
10 production SQL queries and three ML models (churn, clustering, forecast),
and lets anyone ask the warehouse questions in English through a LangChain
SQL agent.

- **End-to-end reproducible**: `bash scripts/smoke_test.sh`.
- **Tested**: 32 pytest checks; ETL validated against ~500K real rows.
- **Production-shaped**: idempotent ETL, generated columns, FK orphan checks,
  a SELECT-only chatbot guardrail, and a fall-back agent that works without an
  LLM API key.
- **Portfolio-ready**: docs, model cards, dashboard specs, and runbooks all
  shipped in `docs/`.

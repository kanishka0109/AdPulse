# Architecture

## Overview

```
   Kaggle CSVs                     ┌────────────┐
   ┌────────────┐                  │  ydata     │
   │ data/raw/  │ ──── profile ──▶ │  HTML      │
   └────────────┘                  └────────────┘
        │
        ▼
   ┌──────────────┐    pandas      ┌───────────────────────────┐
   │ pipeline.etl │ ─── clean ───▶ │  pipeline.load (SQLAlch.) │
   └──────────────┘                └────────────┬──────────────┘
                                                │
                                                ▼
                                ┌──────────────────────────────┐
                                │  MySQL 8 — adpulse star      │
                                │  schema (3 dim + 3 fact + 3  │
                                │  views)                       │
                                └────────────┬──┬──────────────┘
                                             │  │
                  ┌──────────────────────────┘  └────────────────┐
                  ▼                                              ▼
        ┌──────────────────────┐                    ┌────────────────────────┐
        │  Power BI / Tableau  │                    │   ml/training/* + LLM  │
        │  dashboards          │                    │   chatbot (FastAPI)    │
        └──────────────────────┘                    └────────────────────────┘
                                                              │
                                                              ▼
                                                    ┌──────────────────┐
                                                    │ n8n / scripts —  │
                                                    │ weekly digest    │
                                                    └──────────────────┘
```

## Components

| Layer | Code | Purpose |
|---|---|---|
| Ingestion | `pipeline/profile.py` | ydata-profiling reports per raw file |
| Cleaning | `pipeline/clean.py` | dataset-specific transforms (pure functions) |
| Load | `pipeline/load.py` | engine factory, DDL bootstrap, idempotent loaders |
| Orchestration | `pipeline/etl.py` | one-shot `python -m pipeline.etl` |
| Validation | `pipeline/validate.py` | row counts + FK orphan checks |
| Analytics | `sql/analysis/*.sql` | 10 production queries |
| ML | `ml/training/*` | churn (XGBoost), clusters (KMeans), forecast (Prophet) |
| Agent | `chatbot/agent.py` | LLM SQL agent with offline fallback |
| API | `chatbot/api/server.py` | FastAPI for /ask, /health, /schema |
| Automation | `automation/n8n/*` + `automation/scripts/*` | weekly Slack/email digest |

## Why MySQL star schema?
- Stable, well-known, free.
- Generated columns for CTR / ROAS centralize metric math (no drift between
  dashboards and chatbot).
- Star schema keeps queries easy for the LLM to write without
  hallucinating joins.

## Why a dual offline/LLM chatbot?
- The full agent uses an OpenAI/Anthropic LLM via LangChain.
- When no API key is configured, the offline fallback pattern-matches a small
  set of questions to canned safe SQL, so the chatbot is still demoable.

## Idempotency
The ETL truncates the fact and dim tables before loading; re-running produces
the exact same warehouse state. Schema/seed/view files are guarded with
`CREATE … IF NOT EXISTS` / `CREATE OR REPLACE VIEW`.

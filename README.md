<p align="center">
  <img src="assets/logo.svg" alt="AdPulse" width="440"/>
</p>

<h1 align="center">AdPulse</h1>

<p align="center">
  <b>AI-native marketing analytics for teams that can't wait for the weekly report.</b><br/>
  <sub>Unified Meta + Google + Email + CRM · SQL Warehouse · ML Models · Natural-Language Analyst</sub>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/python-3.11-3776AB?logo=python&logoColor=white">
  <img alt="MySQL" src="https://img.shields.io/badge/mysql-8.0-4479A1?logo=mysql&logoColor=white">
  <img alt="LangChain" src="https://img.shields.io/badge/LangChain-AI_Agent-1C3C3C">
  <img alt="Docker" src="https://img.shields.io/badge/docker-ready-2496ED?logo=docker&logoColor=white">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-brightgreen">
</p>

---

**AdPulse** turns fragmented ad-platform data into a single source of truth — then lets anyone ask it questions in plain English. It ingests paid-media data from Meta Ads, Google Ads, and email campaigns, pipes it through a production-grade ETL into a MySQL star-schema warehouse, surfaces insights via Power BI / Tableau dashboards, predicts churn and ROI with ML, and answers natural-language questions through a LangChain SQL analyst chatbot.

Built as a cohesive analytics system — not a collection of notebooks — AdPulse covers every layer a modern data team ships: ingestion, modeling, analytics, ML, GenAI, and automation.

---

## Project Overview

AdPulse takes four real Kaggle datasets (social ads, campaign logs, customer CRM, and email metrics), ingests them through a repeatable Python ETL into a MySQL star-schema warehouse, exposes analytical queries and BI dashboards on top, trains three machine-learning models, and finally offers a natural-language chatbot that answers business questions directly against the warehouse.

The entire system is reproducible: one-command environment setup, a dockerized local stack, CI-enforced linting and SQL validation, and versioned n8n automation workflows.

---

## Features

- **Data Ingestion & Profiling**
  - Automated ydata-profiling HTML reports per dataset
  - Documented data-quality gate before ETL runs

- **Python ETL Pipeline**
  - Modular cleaning functions, idempotent loads, validation step
  - Configurable via YAML; run via a single command or Docker

- **MySQL Star-Schema Warehouse**
  - Dimension and fact tables with generated columns for CTR and ROAS
  - Seeded canonical channels and versioned schema migrations path

- **SQL Analytics Layer**
  - 10+ production-quality analytical queries (campaign performance, weekly trends, RFM segmentation, email funnel, cohort retention, channel attribution, LTV, fatigue, CPA, top performers)

- **BI Dashboards**
  - Power BI (primary) and Tableau (alternative) workbooks
  - CMO Executive Overview + Analyst Campaign Deep Dive
  - Live MySQL connection via ODBC / DirectQuery, consistent design system

- **Machine Learning Models**
  - **Churn prediction** (XGBoost) with business-framed results
  - **Customer clustering** (K-Means over RFM features)
  - **ROI forecasting** (Prophet with weekly + yearly seasonality)

- **AI Analyst Chatbot**
  - LangChain SQL Agent with guardrails, metric tools, and glossary
  - Optional FastAPI server for integration with Slack / n8n
  - Versioned system prompt and few-shot examples

- **Automation**
  - Versioned n8n workflow that emails/Slacks a weekly digest
  - Reusable Python push scripts for Slack and SMTP

- **Developer Experience**
  - Makefile, Docker Compose stack, pre-commit hooks
  - GitHub Actions for lint, test, SQL validation, and notebook smoke runs
  - Comprehensive docs (architecture, data model, model cards, runbooks)

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11 |
| Warehouse | MySQL 8.0 |
| Data access | SQLAlchemy 2.x + PyMySQL |
| ETL | pandas, ydata-profiling |
| ML | scikit-learn, XGBoost, Prophet |
| Notebooks | JupyterLab |
| BI | Power BI Desktop, Tableau Public |
| AI Agent | LangChain, LangChain-OpenAI, ChromaDB (optional) |
| Automation | n8n |
| API (optional) | FastAPI, Uvicorn |
| DevOps | Docker, Docker Compose, GitHub Actions |
| Tooling | ruff, black, sqlfluff, pytest, pre-commit |

---

## Folder Structure (high level)

```
adpulse/
├── configs/        Declarative configuration (pipeline, ml, chatbot, dashboard, n8n)
├── data/           Local raw / processed / profiling / exports (gitignored content)
├── database/       MySQL schema, seeds, views, future migrations
├── sql/analysis/   Analytical queries (one file per business question)
├── pipeline/       Python ETL (clean, load, validate, profile)
├── notebooks/      EDA + ML narrative notebooks
├── ml/             Production ML (features, models, training, evaluation, artifacts)
├── chatbot/        LangChain SQL agent, prompts, tools, FastAPI
├── dashboards/     Power BI / Tableau workbooks + design system
├── automation/     n8n workflows + push scripts
├── scripts/        One-command developer utilities
├── tests/          Unit, integration, and ML tests with fixtures
├── docs/           Architecture, runbooks, model cards, case study
└── .github/        CI workflows and PR / issue templates
```

See the file-by-file reference in [`docs/architecture.md`](docs/architecture.md) for the full map.

---

## Prerequisites

- Python 3.10+ with `venv` or `conda`
- MySQL 8.0+ (local, Railway, or other managed provider)
- MySQL Workbench or DBeaver
- Power BI Desktop (Windows) or Tableau Public
- Git + a GitHub account
- A Kaggle account to download the raw datasets
- An OpenAI or Anthropic API key (for the chatbot phase)
- Docker Desktop (optional but recommended for the local stack)

---

## Setup Instructions

> High-level only — every step is described in detail in `docs/runbooks/local_setup.md`.

1. **Clone the repository** from GitHub onto your machine.
2. **Copy `.env.example` to `.env`** and fill in database credentials and API keys. Never commit this file.
3. **Create a Python virtual environment** and install dependencies from `requirements.txt` (and `requirements-dev.txt` for development).
4. **Download the four Kaggle datasets** listed in `data/README.md` and drop them, unmodified, into `data/raw/`.
5. **Provision the MySQL database** by running the bootstrap script (`scripts/init_database.sh`) which applies every file in `database/schema/` and `database/seeds/` in order.
6. **Profile the raw data** to generate HTML quality reports into `data/profiling/`.
7. **Run the ETL** using the convenience script or Makefile target; verify row counts against `docs/data_model.md`.
8. **Execute the analytical queries** in `sql/analysis/` to confirm the warehouse answers the canonical marketing questions.
9. **Open the Power BI or Tableau workbook** in `dashboards/` and connect it to your MySQL instance.
10. **Train the ML models** using the training scripts in `ml/training/` or the corresponding notebooks in `notebooks/`.
11. **Launch the chatbot** locally via the CLI entry point in `chatbot/app.py`, or run the FastAPI server for Slack/n8n integration.
12. **(Optional) Import the n8n workflow** from `automation/n8n/weekly_digest.workflow.json` and wire up credentials.

A one-shot alternative is `docker compose up`, which provisions MySQL, the Python app, and n8n in a single command.

---

## Development Workflow

- **Run all tests:** use the `test` target in the Makefile.
- **Lint Python:** `ruff` + `black` are enforced in CI.
- **Lint SQL:** `sqlfluff` enforces the conventions in `docs/sql_style_guide.md`.
- **CI:** GitHub Actions runs lint, unit tests, integration tests, SQL validation, and notebook smoke tests on every push.
- **Commits:** follow Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).

---

## Portfolio Deliverables

This repository doubles as a portfolio artefact. The deliverables a hiring manager can explore:

- The full GitHub repo with clean history and CI badges
- HTML data-profiling reports in `data/profiling/`
- 10+ analytical SQL queries in `sql/analysis/`
- Executable EDA + ML notebooks with business narrative
- Two live BI dashboards with a consistent design system
- Three trained ML models with model cards in `docs/ml_model_cards/`
- A natural-language chatbot over the warehouse
- A 1–2 page case study in `docs/case_study/case_study.md`

---

## Documentation Index

- System architecture — `docs/architecture.md`
- Data model (ERD + column definitions) — `docs/data_model.md`
- ETL design decisions — `docs/etl_design.md`
- Metrics glossary — `docs/metrics_glossary.md`
- SQL style guide — `docs/sql_style_guide.md`
- Dashboard specs — `docs/dashboards/`
- ML model cards — `docs/ml_model_cards/`
- Chatbot design & prompt engineering — `docs/chatbot/`
- Runbooks (setup, refresh, incidents) — `docs/runbooks/`
- Case study — `docs/case_study/case_study.md`

---

## Contributing

Contributions are welcome. See `CONTRIBUTING.md` for branch naming, PR expectations, and commit conventions. Please open an issue before large changes so we can align on scope.

---

## License

MIT — see `LICENSE`. The Kaggle datasets are subject to their original licenses and are **not redistributed** in this repository.

---

## Acknowledgements

- Kaggle dataset authors for the raw data
- Built on the *AdPulse — End-to-End Marketing Analytics Platform* reference architecture (v1.0, April 2026)

# Local setup runbook

Target audience: a new contributor with no prior context.

## Prerequisites
- Python 3.11+
- MySQL 8.0+ (local or Docker)
- Git

## 1. Clone and install
```bash
git clone <repo-url> adpulse
cd adpulse
# macOS / Linux
bash scripts/setup_env.sh
# Windows
powershell -File scripts/setup_env.ps1
```

## 2. Configure
```
cp .env.example .env
# edit DB_*, OPENAI_API_KEY, SLACK_WEBHOOK_URL as needed
```

## 3. Verify DB connectivity
```bash
python scripts/check_db_connection.py
# Expected: "Connected! Result: 1"
```

## 4. Run the ETL
```bash
python -m pipeline.etl
```
Expected end-state row counts are in `docs/data_model.md`.

## 5. Train ML models
```bash
python -m ml.training.train_churn
python -m ml.training.train_clustering
python -m ml.training.train_forecast
```
Artifacts land in `ml/artifacts/` and model cards are written to
`docs/ml_model_cards/`.

## 6. Launch the chatbot
```bash
python -m chatbot.app             # CLI REPL
# or
uvicorn chatbot.api.server:app    # HTTP at :8000
```

## 7. Run all tests
```bash
pytest -q
```

## Docker alternative
```bash
docker compose up -d
docker compose exec app python -m pipeline.etl
```

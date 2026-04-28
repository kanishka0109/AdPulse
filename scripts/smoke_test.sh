#!/usr/bin/env bash
# End-to-end smoke test against a real DB.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "==> Unit tests"
pytest tests/unit -q

echo "==> ETL"
python -m pipeline.etl

echo "==> Train all ML models"
python -m ml.training.train_churn
python -m ml.training.train_clustering
python -m ml.training.train_forecast

echo "==> SQL analysis dry-run"
pytest tests/integration -q

echo "==> Chatbot canned question"
echo -e "top campaigns by ROAS\nexit" | python -m chatbot.app

echo "Smoke test passed."

# Developer convenience targets.
# One-command ergonomics for Linux/macOS. Windows users can prefer scripts/*.ps1
# or run `make` under WSL / Git Bash.

.PHONY: install lint format test etl profile train-all train-churn train-clustering \
        train-forecast chatbot api docker-up docker-down docker-build clean

install:
	pip install -r requirements.txt
	pip install -r requirements-dev.txt
	pre-commit install || true

lint:
	ruff check .
	black --check .

format:
	ruff check --fix .
	black .

test:
	pytest --cov

etl:
	python -m pipeline.etl

profile:
	python -m pipeline.profile

train-churn:
	python -m ml.training.train_churn

train-clustering:
	python -m ml.training.train_clustering

train-forecast:
	python -m ml.training.train_forecast

train-all: train-churn train-clustering train-forecast

chatbot:
	python -m chatbot.app

api:
	uvicorn chatbot.api.server:app --reload --host 0.0.0.0 --port 8000

docker-build:
	docker compose build

docker-up:
	docker compose up -d

docker-down:
	docker compose down

clean:
	rm -rf .pytest_cache .ruff_cache .coverage data/processed/*.log
	find . -type d -name __pycache__ -exec rm -rf {} +

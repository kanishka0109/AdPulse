# Developer convenience targets.
# One-command ergonomics for Linux/macOS. Windows users should prefer scripts/*.ps1.

.PHONY: install lint format test etl profile dashboard-refresh chatbot docker-up docker-down

install:
	pip install -r requirements.txt
	pip install -r requirements-dev.txt
	pre-commit install

lint:
	ruff check .
	black --check .
	sqlfluff lint sql/

format:
	ruff check --fix .
	black .
	sqlfluff fix sql/

test:
	pytest --cov

etl:
	python -m pipeline.run

profile:
	python -m pipeline.profile

dashboard-refresh:
	python scripts/refresh_dashboards.py

chatbot:
	python -m chatbot.app

docker-up:
	docker compose up -d

docker-down:
	docker compose down

#!/usr/bin/env bash
# macOS/Linux onboarding: venv + dependencies + .env.
set -euo pipefail
cd "$(dirname "$0")/.."

if [ ! -d venv ]; then
  python3 -m venv venv
fi
# shellcheck disable=SC1091
source venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Copied .env.example -> .env. Edit DB_* and API keys before running ETL."
fi

echo "Setup complete. Activate with: source venv/bin/activate"

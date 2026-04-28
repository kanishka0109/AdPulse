#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p data/processed
ts=$(date -u +%Y%m%dT%H%M%SZ)
log="data/processed/etl_${ts}.log"
echo "Logging to $log"
python -m pipeline.etl 2>&1 | tee "$log"

#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python scripts/export_query_results.py

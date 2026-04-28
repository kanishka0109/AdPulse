#!/usr/bin/env bash
# Bootstrap MySQL: applies schema/, seeds/, and views/ in order.
# Reads DB_* from .env. Idempotent.
set -euo pipefail

cd "$(dirname "$0")/.."

if [ -f .env ]; then
  set -a
  # shellcheck disable=SC1091
  source .env
  set +a
fi

: "${DB_HOST:?DB_HOST not set}"
: "${DB_PORT:?DB_PORT not set}"
: "${DB_USER:?DB_USER not set}"
: "${DB_PASSWORD:?DB_PASSWORD not set}"

apply() {
  local file=$1
  echo "==> applying $file"
  mysql -h "$DB_HOST" -P "$DB_PORT" -u "$DB_USER" --password="$DB_PASSWORD" < "$file"
}

for f in database/schema/*.sql; do apply "$f"; done
for f in database/seeds/*.sql;  do apply "$f"; done
for f in database/views/*.sql;  do apply "$f"; done

echo "Database bootstrap complete."

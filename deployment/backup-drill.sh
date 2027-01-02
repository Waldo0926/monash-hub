#!/usr/bin/env bash
#
# Restore-drill the newest Monash Hub backup into a disposable temporary
# PostgreSQL database, verify table count and core row counts, then drop the
# temporary database. Never modifies the production database or existing dumps.
#
#   deployment/backup-drill.sh
#   deployment/backup-drill.sh /opt/monash-hub/backups/monashhub-20270102T044000Z.sql.gz
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-/opt/monash-hub/repo}"
BACKUP_DIR="${BACKUP_DIR:-/opt/monash-hub/backups}"
MIN_TABLES="${MIN_TABLES:-10}"
NO_NOTIFY="${NO_NOTIFY:-0}"
COMPOSE=(docker compose -p monash-hub)

backup="${1:-}"
if [[ -z "$backup" ]]; then
  while IFS= read -r candidate; do
    backup="$candidate"
    break
  done < <(ls -1t "$BACKUP_DIR"/monashhub-*.sql.gz 2>/dev/null || true)
fi

if [[ -z "$backup" || ! -f "$backup" ]]; then
  echo "FAIL: no backup file found to restore-drill in $BACKUP_DIR" >&2
  exit 1
fi

gzip -t "$backup"

cd "$PROJECT_DIR"
db_user="$(sed -n 's/^POSTGRES_USER=//p' .env | tail -1)"
db_pass="$(sed -n 's/^POSTGRES_PASSWORD=//p' .env | tail -1)"
db_name="$(sed -n 's/^POSTGRES_DB=//p' .env | tail -1)"
db_user="${db_user:-monashhub}"
db_name="${db_name:-monashhub}"

stamp="$(date -u +%Y%m%d%H%M%S)"
tmp_db="monashhub_drill_${stamp}_$$"
if [[ "$tmp_db" == "$db_name" ]]; then
  echo "FAIL: temporary database name matches production database" >&2
  exit 1
fi

cleanup() {
  "${COMPOSE[@]}" exec -T postgres psql -v ON_ERROR_STOP=1 -U "$db_user" -d postgres \
    -c "DROP DATABASE IF EXISTS \"$tmp_db\" WITH (FORCE);" >/dev/null 2>&1 || true
}
trap cleanup EXIT

notify_failure() {
  local reason="$1"
  echo "FAIL: $reason" >&2
  if [[ "$NO_NOTIFY" != "1" ]]; then
    "${COMPOSE[@]}" exec -T api python -m app.core.notify \
      "Monash Hub backup restore drill failed" "$reason" || true
  fi
}

echo "Restore drill: $(basename "$backup") -> temporary database $tmp_db"

if ! "${COMPOSE[@]}" exec -T postgres psql -v ON_ERROR_STOP=1 -U "$db_user" -d postgres \
  -c "CREATE DATABASE \"$tmp_db\";" >/dev/null; then
  notify_failure "Could not create temporary database $tmp_db for $(basename "$backup")"
  exit 1
fi

if ! gunzip -c "$backup" | "${COMPOSE[@]}" exec -T postgres \
  psql -v ON_ERROR_STOP=1 -U "$db_user" -d "$tmp_db" >/dev/null; then
  notify_failure "psql restore failed for $(basename "$backup") into $tmp_db"
  exit 1
fi

drill_url="postgresql+psycopg://${db_user}:${db_pass}@postgres:5432/${tmp_db}"
if ! output="$("${COMPOSE[@]}" exec -T api python -m app.core.backup_check verify-db \
  --database-url "$drill_url" --min-tables "$MIN_TABLES" --json 2>&1)"; then
  notify_failure "Verification failed for $(basename "$backup"): $output"
  exit 1
fi

echo "PASS: $(basename "$backup") verified on $tmp_db"
echo "$output"
